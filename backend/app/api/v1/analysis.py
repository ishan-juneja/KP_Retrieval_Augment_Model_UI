"""
Analysis API endpoints for query analysis results
Handles filtering, searching, and exporting query analysis data
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, desc
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime, timedelta
import pandas as pd

from app.core.database import get_db
from app.models.database import QueryAnalysisResult as DBQueryAnalysisResult
from app.models.schemas import (
    QueryAnalysisResult,
    FilterParams,
    PaginatedResponse,
    PaginationInfo,
    APIResponse,
    DashboardKPIs,
    ChartData,
    ScoreDistribution,
    DiagnosisDistribution,
    TimeSeriesData,
    ArticlePerformanceData
)

# Import enhanced analytics
from .enhanced_analytics import router as enhanced_analytics_router

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Include enhanced analytics routes
router.include_router(enhanced_analytics_router, prefix="/enhanced", tags=["Enhanced Analytics"])


@router.get("/queries", response_model=PaginatedResponse)
async def get_query_analysis_results(
    filters: FilterParams = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated query analysis results with filtering
    """
    try:
        # Build query with filters
        query = select(DBQueryAnalysisResult)
        
        # Apply filters (simplified for now)
        if filters.diagnosis:
            query = query.where(DBQueryAnalysisResult.query_diagnosis.in_(filters.diagnosis))
        
        if filters.search_query:
            search_term = f"%{filters.search_query}%"
            query = query.where(
                or_(
                    DBQueryAnalysisResult.user_query.ilike(search_term),
                    DBQueryAnalysisResult.llm_answer.ilike(search_term)
                )
            )
        
        # Count total items
        count_query = select(func.count()).select_from(query.subquery())
        count_result = await db.execute(count_query)
        total_items = count_result.scalar()
        
        # Apply pagination
        query = query.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)
        
        # Execute query
        result = await db.execute(query)
        items = result.scalars().all()
        
        # Calculate pagination info
        total_pages = (total_items + filters.page_size - 1) // filters.page_size
        
        pagination = PaginationInfo(
            page=filters.page,
            page_size=filters.page_size,
            total_pages=total_pages,
            total_items=total_items,
            has_next=filters.page < total_pages,
            has_previous=filters.page > 1
        )
        
        # Convert to response format
        response_items = [
            QueryAnalysisResult(
                id=str(item.id),
                query_id=item.query_id,
                user_query=item.user_query,
                top_score=item.top_score,
                avg_score=item.avg_score,
                top_match_article_id=item.top_match_article_id,
                top_match_segment_type=item.top_match_segment_type,
                retrieved_segments=item.retrieved_segments or [],
                retrieved_article_ids=item.retrieved_article_ids or [],
                matched_score_threshold=item.matched_score_threshold,
                answer_provided=item.answer_provided,
                llm_answer=item.llm_answer,
                query_quality=item.query_quality,
                query_diagnosis=item.query_diagnosis,
                answer_score=item.answer_score,
                answer_label=item.answer_label,
                kb_recommendation=item.kb_recommendation,
                session_id=str(item.session_id) if item.session_id else None,
                created_at=item.created_at,
                updated_at=item.updated_at
            )
            for item in items
        ]
        
        return PaginatedResponse(items=response_items, pagination=pagination)
        
    except Exception as e:
        logger.error(f"Error getting query analysis results: {e}")
        raise HTTPException(status_code=500, detail="Failed to get analysis results")


@router.get("/dashboard/kpis", response_model=DashboardKPIs)
async def get_dashboard_kpis(
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive dashboard KPIs calculated from query analysis data
    """
    try:
        # Get total queries
        total_queries_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
        )
        total_queries = total_queries_result.scalar() or 0
        
        # Get average scores
        avg_scores_result = await db.execute(
            select(
                func.avg(DBQueryAnalysisResult.top_score).label('avg_top_score'),
                func.avg(DBQueryAnalysisResult.answer_score).label('avg_answer_score')
            )
        )
        avg_scores = avg_scores_result.first()
        avg_top_score = float(avg_scores.avg_top_score) if avg_scores.avg_top_score else 0.0
        avg_answer_score = float(avg_scores.avg_answer_score) if avg_scores.avg_answer_score else 0.0
        
        # Get resolution percentage (queries marked as 'resolved')
        resolved_count_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
            .where(DBQueryAnalysisResult.query_diagnosis == 'resolved')
        )
        resolved_count = resolved_count_result.scalar() or 0
        resolved_percentage = (resolved_count / total_queries * 100) if total_queries > 0 else 0
        
        # Get threshold met percentage
        threshold_met_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
            .where(DBQueryAnalysisResult.matched_score_threshold == True)
        )
        threshold_met_count = threshold_met_result.scalar() or 0
        threshold_met_percentage = (threshold_met_count / total_queries * 100) if total_queries > 0 else 0
        
        # Get answer provided percentage
        answer_provided_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
            .where(DBQueryAnalysisResult.answer_provided == True)
        )
        answer_provided_count = answer_provided_result.scalar() or 0
        answer_provided_percentage = (answer_provided_count / total_queries * 100) if total_queries > 0 else 0
        
        # Calculate period comparison (last 30 days vs previous 30 days)
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        sixty_days_ago = now - timedelta(days=60)
        
        # Recent period queries
        recent_queries_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
            .where(DBQueryAnalysisResult.created_at >= thirty_days_ago)
        )
        recent_queries = recent_queries_result.scalar() or 0
        
        # Previous period queries
        previous_queries_result = await db.execute(
            select(func.count(DBQueryAnalysisResult.id))
            .where(
                and_(
                    DBQueryAnalysisResult.created_at >= sixty_days_ago,
                    DBQueryAnalysisResult.created_at < thirty_days_ago
                )
            )
        )
        previous_queries = previous_queries_result.scalar() or 0
        
        # Calculate changes
        queries_change = ((recent_queries - previous_queries) / previous_queries * 100) if previous_queries > 0 else 0
        
        return DashboardKPIs(
            total_queries=total_queries,
            avg_top_score=avg_top_score,
            avg_answer_score=avg_answer_score,
            resolved_percentage=resolved_percentage,
            avg_processing_time_ms=0,  # TODO: Add processing time tracking
            total_tokens_used=0,  # TODO: Add token usage tracking
            threshold_met_percentage=threshold_met_percentage,
            answer_provided_percentage=answer_provided_percentage,
            period_comparison={
                "queries_change": queries_change,
                "score_change": 0,  # TODO: Calculate score change
                "resolution_change": 0  # TODO: Calculate resolution change
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting dashboard KPIs: {e}")
        raise HTTPException(status_code=500, detail="Failed to get dashboard KPIs")


@router.get("/dashboard/charts", response_model=ChartData)
async def get_dashboard_charts(
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive chart data for analytics dashboard
    """
    try:
        # Get all analysis results for chart calculations
        result = await db.execute(select(DBQueryAnalysisResult))
        all_results = result.scalars().all()
        
        # Convert to list for easier processing
        results_list = list(all_results)
        
        # 1. Score Distribution
        score_distribution = _calculate_score_distribution(results_list)
        
        # 2. Diagnosis Distribution
        diagnosis_distribution = _calculate_diagnosis_distribution(results_list)
        
        # 3. Time Series Data (last 30 days)
        time_series = await _calculate_time_series_data(db)
        
        # 4. Article Performance
        article_performance = await _calculate_article_performance(db)
        
        return ChartData(
            score_distribution=score_distribution,
            diagnosis_distribution=diagnosis_distribution,
            time_series=time_series,
            article_performance=article_performance
        )
        
    except Exception as e:
        logger.error(f"Error getting dashboard charts: {e}")
        raise HTTPException(status_code=500, detail="Failed to get dashboard charts")


def _calculate_score_distribution(results: List[DBQueryAnalysisResult]) -> List[ScoreDistribution]:
    """
    Calculate score distribution for top scores
    """
    score_ranges = [
        (0.0, 0.2, "0.0-0.2"),
        (0.2, 0.4, "0.2-0.4"),
        (0.4, 0.6, "0.4-0.6"),
        (0.6, 0.8, "0.6-0.8"),
        (0.8, 1.0, "0.8-1.0")
    ]
    
    distribution = []
    total_count = len(results)
    
    for min_score, max_score, range_label in score_ranges:
        count = sum(1 for r in results if min_score <= r.top_score < max_score)
        percentage = (count / total_count * 100) if total_count > 0 else 0
        
        distribution.append(ScoreDistribution(
            score_range=range_label,
            count=count,
            percentage=percentage
        ))
    
    return distribution


def _calculate_diagnosis_distribution(results: List[DBQueryAnalysisResult]) -> List[DiagnosisDistribution]:
    """
    Calculate diagnosis distribution with colors
    """
    diagnosis_colors = {
        'resolved': '#10B981',
        'unclear_query': '#F59E0B',
        'kb_missing': '#EF4444',
        'both_possible': '#8B5CF6',
        'hallucination': '#F97316',
        'uncertain': '#6B7280'
    }
    
    diagnosis_counts = {}
    total_count = len(results)
    
    for result in results:
        diagnosis = result.query_diagnosis
        diagnosis_counts[diagnosis] = diagnosis_counts.get(diagnosis, 0) + 1
    
    distribution = []
    for diagnosis, count in diagnosis_counts.items():
        percentage = (count / total_count * 100) if total_count > 0 else 0
        distribution.append(DiagnosisDistribution(
            diagnosis=diagnosis,
            count=count,
            percentage=percentage,
            color=diagnosis_colors.get(diagnosis, '#6B7280')
        ))
    
    return distribution


async def _calculate_time_series_data(db: AsyncSession) -> List[TimeSeriesData]:
    """
    Calculate time series data for the last 30 days
    """
    now = datetime.utcnow()
    thirty_days_ago = now - timedelta(days=30)
    
    # Get daily aggregated data
    result = await db.execute(
        select(
            func.date(DBQueryAnalysisResult.created_at).label('date'),
            func.count(DBQueryAnalysisResult.id).label('query_count'),
            func.avg(DBQueryAnalysisResult.top_score).label('avg_top_score'),
            func.avg(DBQueryAnalysisResult.answer_score).label('avg_answer_score'),
            func.count(DBQueryAnalysisResult.query_diagnosis).label('resolved_count')
        )
        .where(DBQueryAnalysisResult.created_at >= thirty_days_ago)
        .group_by(func.date(DBQueryAnalysisResult.created_at))
        .order_by(func.date(DBQueryAnalysisResult.created_at))
    )
    
    daily_data = result.all()
    
    time_series = []
    for row in daily_data:
        time_series.append(TimeSeriesData(
            date=row.date.isoformat(),
            query_count=row.query_count,
            avg_top_score=float(row.avg_top_score) if row.avg_top_score else 0.0,
            avg_answer_score=float(row.avg_answer_score) if row.avg_answer_score else 0.0,
            resolved_count=row.resolved_count
        ))
    
    return time_series


async def _calculate_article_performance(db: AsyncSession) -> List[ArticlePerformanceData]:
    """
    Calculate article performance metrics
    """
    # Get top articles by query count with performance metrics
    result = await db.execute(
        select(
            DBQueryAnalysisResult.top_match_article_id,
            func.count(DBQueryAnalysisResult.id).label('query_count'),
            func.avg(DBQueryAnalysisResult.top_score).label('avg_top_score'),
            func.avg(DBQueryAnalysisResult.answer_score).label('avg_answer_score'),
            func.count(DBQueryAnalysisResult.query_diagnosis).label('resolved_count')
        )
        .where(DBQueryAnalysisResult.top_match_article_id.isnot(None))
        .group_by(DBQueryAnalysisResult.top_match_article_id)
        .having(func.count(DBQueryAnalysisResult.id) >= 5)  # Only articles with 5+ queries
        .order_by(desc(func.count(DBQueryAnalysisResult.id)))
        .limit(20)  # Top 20 articles
    )
    
    article_data = result.all()
    
    performance = []
    for row in article_data:
        total_queries = row.query_count
        resolved_count = row.resolved_count
        resolved_rate = (resolved_count / total_queries * 100) if total_queries > 0 else 0
        
        performance.append(ArticlePerformanceData(
            article_id=str(row.top_match_article_id),
            article_title=f"Article {row.top_match_article_id}",  # TODO: Get actual title from articles table
            query_count=total_queries,
            avg_top_score=float(row.avg_top_score) if row.avg_top_score else 0.0,
            avg_answer_score=float(row.avg_answer_score) if row.avg_answer_score else 0.0,
            resolved_rate=resolved_rate
        ))
    
    return performance


@router.get("/export")
async def export_query_analysis(
    filters: FilterParams = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Export query analysis results as CSV
    """
    try:
        # Build query with filters
        query = select(DBQueryAnalysisResult)
        
        # Apply filters
        if filters.diagnosis:
            query = query.where(DBQueryAnalysisResult.query_diagnosis.in_(filters.diagnosis))
        
        if filters.search_query:
            search_term = f"%{filters.search_query}%"
            query = query.where(
                or_(
                    DBQueryAnalysisResult.user_query.ilike(search_term),
                    DBQueryAnalysisResult.llm_answer.ilike(search_term)
                )
            )
        
        # Execute query
        result = await db.execute(query)
        items = result.scalars().all()
        
        # Convert to DataFrame for CSV export
        data = []
        for item in items:
            data.append({
                'query_id': item.query_id,
                'user_query': item.user_query,
                'top_score': item.top_score,
                'avg_score': item.avg_score,
                'top_match_article_id': item.top_match_article_id,
                'query_quality': item.query_quality,
                'query_diagnosis': item.query_diagnosis,
                'answer_score': item.answer_score,
                'answer_label': item.answer_label,
                'created_at': item.created_at.isoformat() if item.created_at else None
            })
        
        df = pd.DataFrame(data)
        
        # Generate CSV content
        csv_content = df.to_csv(index=False)
        
        return {
            "success": True,
            "data": {
                "csv_content": csv_content,
                "filename": f"query_analysis_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv",
                "record_count": len(data)
            },
            "message": f"Successfully exported {len(data)} records"
        }
        
    except Exception as e:
        logger.error(f"Error exporting query analysis: {e}")
        raise HTTPException(status_code=500, detail="Failed to export analysis results") 