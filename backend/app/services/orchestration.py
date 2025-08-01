# app/services/orchestration.py
"""Centralised service layer for coordinating RAG → Database → Analytics flows.

This layer keeps **all database‑writes** in one place, so the rest of your
FastAPI endpoints only orchestrate HTTP concerns (validation / auth / routing)
and _delegate_ business logic here.

No Celery required – everything is async & can be executed via
`FastAPI.BackgroundTasks` or a simple `asyncio.create_task()` call.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, date
from typing import Any, List, Dict, Sequence

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import (
    Article,
    ArticleMetrics,
    QueryAnalysisResult,
)
from app.api.pipelines.rag_pipeline import get_rag_pipeline

# --------------------------------------------------------------------------------------
# ── ARTICLE INGESTION & EMBEDDING ─────────────────────────────────────────────────────
# --------------------------------------------------------------------------------------

async def upsert_article(
    db: AsyncSession,
    *,
    article_id: str,
    title: str | None = None,
    keywords: str | None = None,
    functional_area: str | None = None,
    functional_subject: str | None = None,
    content: str | None = None,
) -> Article:
    """Create or update an ``Article`` row and return it.

    If the article is **new** we also kick‑off an *embedding* task so the RAG
    index stays in sync automatically.
    """
    result = await db.execute(select(Article).where(Article.id == article_id))
    article: Article | None = result.scalar_one_or_none()

    is_new = article is None

    if is_new:
        article = Article(id=article_id)
        db.add(article)

    # Always update mutable fields – they might have changed.
    article.title = title or article.title
    article.keywords = keywords or article.keywords
    article.functional_area = functional_area or article.functional_area
    article.functional_subject = functional_subject or article.functional_subject
    article.updated_at = datetime.utcnow()

    # Persist now so we have an ID for FK references later.
    await db.commit()

    # If the article is *brand new*, embed it _after_ commit so the DB row is visible.
    if is_new and content:
        asyncio.create_task(_embed_article_background(article_id, content))

    return article


async def _embed_article_background(article_id: str, content: str) -> None:
    """Fire‑and‑forget embedding helper (no DB writes)."""
    rag = get_rag_pipeline()

    try:
        # Build minimal pandas‑like row expected by ``embed_single_article``
        dummy_row = {
            "Id": article_id,
            "CleanedArticleBody": content,
            "Title": "",
        }
        await rag.re_embed_article(article_row=dummy_row)  # type: ignore[arg-type]
    except Exception as exc:  # pragma: no cover – we only log.
        import logging

        logging.exception("Embedding failed for %s: %s", article_id, exc)


# --------------------------------------------------------------------------------------
# ── QUERY → ANALYSIS PERSISTENCE ───────────────────────────────────────────────────────
# --------------------------------------------------------------------------------------

async def store_query_analysis(
    db: AsyncSession,
    analysis_payload: Dict[str, Any],
) -> QueryAnalysisResult:
    """Persist *one* ``QueryAnalysisResult`` + cascade updates to related tables."""

    analysis = QueryAnalysisResult(**analysis_payload)
    db.add(analysis)
    await db.commit()

    # Refresh article‑level metrics *after* commit so we can aggregate reliably.
    if analysis.top_match_article_id:
        await update_article_metrics(db, analysis.top_match_article_id)

    return analysis


# --------------------------------------------------------------------------------------
# ── ARTICLE METRICS AGGREGATION ────────────────────────────────────────────────────────
# --------------------------------------------------------------------------------------

async def update_article_metrics(db: AsyncSession, article_id: str) -> None:
    """Re‑compute per‑day and lifetime metrics for an article.

    This is **idempotent** & safe to call whenever new ``QueryAnalysisResult``
    rows arrive.
    """
    # Aggregate *all‑time* figures ------------------------------------------------------
    total_q, avg_top, avg_ans, resolved = (
        (await db.execute(
            select(
                func.count(QueryAnalysisResult.id),
                func.avg(QueryAnalysisResult.top_score),
                func.avg(QueryAnalysisResult.answer_score),
                func.sum(
                    func.case((QueryAnalysisResult.query_diagnosis == "resolved", 1), else_=0)
                ),
            ).where(QueryAnalysisResult.top_match_article_id == article_id)
        ))
        .first()
        ._asdict()
        .values()
    )

    # Upsert ``Article`` summary fields -------------------------------------------------
    await db.execute(
        update(Article)
        .where(Article.id == article_id)
        .values(
            total_queries=total_q,
            avg_performance_score=avg_top,
            updated_at=datetime.utcnow(),
        )
    )

    # Aggregate **daily** metrics -------------------------------------------------------
    rows: Sequence[tuple[date, int, float, float, int]] = (
        (await db.execute(
            select(
                func.date_trunc("day", QueryAnalysisResult.created_at).label("d"),
                func.count(QueryAnalysisResult.id),
                func.avg(QueryAnalysisResult.top_score),
                func.avg(QueryAnalysisResult.answer_score),
                func.sum(
                    func.case((QueryAnalysisResult.query_diagnosis == "resolved", 1), else_=0)
                ),
            )
            .where(QueryAnalysisResult.top_match_article_id == article_id)
            .group_by("d")
            .order_by("d")
        ))
        .all()
    )

    # Compare with existing ``ArticleMetrics`` rows & upsert.
    existing: Dict[date, ArticleMetrics] = {
        m.date.date(): m
        for m in (
            await db.execute(
                select(ArticleMetrics).where(ArticleMetrics.article_id == article_id)
            )
        ).scalars()
    }

    for d, q_cnt, avg_t, avg_a, resolved_n in rows:
        d_date = d.date()  # normalise to date
        resolution_rate = resolved_n / q_cnt if q_cnt else 0

        if d_date in existing:
            metr = existing[d_date]
            metr.query_count = q_cnt
            metr.avg_top_score = avg_t
            metr.avg_answer_score = avg_a
            metr.resolved_count = resolved_n
            metr.resolution_rate = resolution_rate
        else:
            db.add(
                ArticleMetrics(
                    article_id=article_id,
                    date=d_date,
                    query_count=q_cnt,
                    avg_top_score=avg_t,
                    avg_answer_score=avg_a,
                    resolved_count=resolved_n,
                    resolution_rate=resolution_rate,
                )
            )

    await db.commit()


# --------------------------------------------------------------------------------------
# ── BULK HELPERS (CSV / DIAGNOSTICS) ───────────────────────────────────────────────────
# --------------------------------------------------------------------------------------

async def bulk_upsert_articles(
    db: AsyncSession,
    *,
    rows: List[Dict[str, Any]],
) -> None:
    """High‑throughput CSV helper to upsert articles & schedule embeddings."""
    tasks: List[asyncio.Task] = []
    for row in rows:
        article = await upsert_article(
            db,
            article_id=str(row.get("Id")),
            title=row.get("Title"),
            keywords=row.get("Keywords"),
            functional_area=row.get("FunctionalArea"),
            functional_subject=row.get("FunctionalSubject"),
            content=row.get("CleanedArticleBody"),
        )
        # ``upsert_article`` schedules its own embedding when needed – nothing to do.

    # Nothing to await – DB commits happen inside ``upsert_article``.


async def run_diagnostics_for_article(
    db: AsyncSession,
    *,
    article_id: str,
    queries: List[str],
    namespace: str = "knowledge-articles",
    top_k: int = 5,
):
    """Generate analysis for a *list* of diagnostic queries and persist all rows."""
    rag = get_rag_pipeline()
    tasks: List[asyncio.Task] = []

    for idx, q in enumerate(queries):
        tasks.append(
            asyncio.create_task(
                _diagnostic_worker(q, idx, article_id, namespace, top_k, db))
        )

    await asyncio.gather(*tasks)


async def _diagnostic_worker(
    query: str,
    idx: int,
    article_id: str,
    namespace: str,
    top_k: int,
    db: AsyncSession,
):
    rag = get_rag_pipeline()
    answer, context, matches = await rag.process_single_query(
        query=query,
        chat_history=None,
        top_k=top_k,
        namespace=namespace,
    )

    analysis_payload = {
        "query_id": f"diag_{article_id}_{idx}",
        "user_query": query,
        "top_score": matches[0]["score"] if matches else None,
        "avg_score": sum(m["score"] for m in matches) / len(matches) if matches else None,
        "top_match_article_id": article_id,
        "retrieved_segments": matches,
        "matched_score_threshold": (matches[0]["score"] > 0.75) if matches else None,
        "answer_provided": bool(answer),
        "llm_answer": answer,
        "query_quality": None,  # You can call ``rag.analyze_query_quality`` here if desired.
        "query_diagnosis": None,
        "answer_score": None,
        "answer_label": None,
        "kb_recommendation": None,
        "created_at": datetime.utcnow(),
    }

    await store_query_analysis(db, analysis_payload)
