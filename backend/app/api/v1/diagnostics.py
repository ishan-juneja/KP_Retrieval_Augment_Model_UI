"""
Diagnostics API endpoints
Handles article testing and diagnostic analysis
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import logging

from app.core.database import get_db
from app.core.database import AsyncSessionLocal
from app.models.schemas import APIResponse
from app.api.pipelines.rag_pipeline import get_rag_pipeline
import pandas as pd, uuid, os, tempfile, logging
from datetime import datetime
from app.models.database import BatchJob, QueryAnalysisResult
from app.models.schemas import BatchJobOut

from sqlalchemy import select

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


# @router.post("/articles/{article_id}/run_diagnostics", response_model=BatchJob)
@router.post("/diagnostics", response_model=BatchJobOut)
async def run_article_diagnostics(
    article_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Generate test queries for an article and run batch analysis."""
    try:
        # Load article body from CSV (simple approach)
        df = pd.read_csv("KP_RAG/Knowledge_Handling/articles_export_cleaned.csv")
        row = df.loc[df["Id"].astype(str) == str(article_id)]
        if row.empty:
            raise HTTPException(status_code=404, detail="Article not found in CSV")

        article_text = str(row.iloc[0]["CleanedArticleBody"])

        rag = get_rag_pipeline()
        queries = await rag.generate_test_queries_for_article(article_text)

        # Build temporary CSV with required columns query_id,user_query
        temp_dir = tempfile.mkdtemp(prefix="diag_")
        csv_path = os.path.join(temp_dir, f"diagnostics_{article_id}.csv")
        pd.DataFrame({"query_id": [f"diag_{i}" for i in range(len(queries))], "user_query": queries}).to_csv(csv_path, index=False)

        # Create batch job entry (status processing)
        job_id = str(uuid.uuid4())
        job = BatchJob(
            id=job_id,
            filename=os.path.basename(csv_path),
            original_filename=os.path.basename(csv_path),
            file_size=os.path.getsize(csv_path),
            status="processing",
            total_queries=len(queries),
            processed_queries=0,
            started_at=datetime.utcnow()
        )
        db.add(job)
        await db.commit()

        # Schedule background batch processing using existing utility
        from app.api.v1.batch import run_batch_job  # avoid circular import
        background_tasks.add_task(run_batch_job, job_id, csv_path, "knowledge-articles", 5)

        return job
    except Exception as e:
        logging.error(f"Diagnostics failed: {e}")
        raise HTTPException(status_code=500, detail="Diagnostics failed") 
    
    