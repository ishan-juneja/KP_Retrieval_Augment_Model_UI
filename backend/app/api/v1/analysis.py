"""
Analysis API endpoints for query analysis results
Handles filtering, searching, and exporting query analysis data
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import List, Optional
import logging

from app.core.database import get_db
from app.models.database import QueryAnalysisResult as DBQueryAnalysisResult
from app.models.schemas import (
    QueryAnalysisResult,
    FilterParams,
    PaginatedResponse,
    PaginationInfo,
    APIResponse
)

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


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


@router.get("/export")
async def export_query_analysis(
    filters: FilterParams = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Export query analysis results as CSV
    """
    # TODO: Implement CSV export functionality
    return {"message": "Export functionality coming soon"} 