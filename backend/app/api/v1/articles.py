"""
Articles API endpoints for article management and insights
Handles article CRUD, performance analysis, and query generation
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
import pandas as pd
import logging
import uuid
import tempfile
import os
from datetime import datetime

from app.core.database import get_db
from app.api.pipelines.rag_pipeline import get_rag_pipeline, RAGPipeline
from app.models.database import Article as DBArticle
from app.models.schemas import (
    Article,
    ArticleInsights,
    APIResponse
)

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


@router.get("/", response_model=List[Article])
async def list_articles(
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of articles
    """
    try:
        result = await db.execute(
            select(DBArticle)
            .offset(offset)
            .limit(limit)
        )
        articles = result.scalars().all()
        
        return [
            Article(
                id=str(article.id),
                title=article.title,
                content=article.content,
                keywords=article.keywords,
                functional_area=article.functional_area,
                functional_subject=article.functional_subject,
                last_embedded_at=article.last_embedded_at.isoformat() if article.last_embedded_at else None,
                total_queries=article.total_queries,
                avg_performance_score=article.avg_performance_score,
                avg_answer_score=article.avg_answer_score,
                resolution_rate=article.resolution_rate,
                query_qualities=article.query_qualities,
                query_diagnoses=article.query_diagnoses,
                answer_labels=article.answer_labels,
                sample_queries=article.sample_queries,
                created_at=article.created_at.isoformat(),
                updated_at=article.updated_at.isoformat()
            )
            for article in articles
        ]
        
    except Exception as e:
        logger.error(f"Error listing articles: {e}")
        raise HTTPException(status_code=500, detail="Failed to list articles")


@router.get("/{article_id}", response_model=Article)
async def get_article(
    article_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get specific article by ID
    """
    try:
        result = await db.execute(
            select(DBArticle).where(DBArticle.id == article_id)
        )
        article = result.scalar_one_or_none()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        return Article(
            id=str(article.id),
            title=article.title,
            content=article.content,
            keywords=article.keywords,
            functional_area=article.functional_area,
            functional_subject=article.functional_subject,
            last_embedded_at=article.last_embedded_at.isoformat() if article.last_embedded_at else None,
            total_queries=article.total_queries,
            avg_performance_score=article.avg_performance_score,
            avg_answer_score=article.avg_answer_score,
            resolution_rate=article.resolution_rate,
            query_qualities=article.query_qualities,
            query_diagnoses=article.query_diagnoses,
            answer_labels=article.answer_labels,
            sample_queries=article.sample_queries,
            created_at=article.created_at.isoformat(),
            updated_at=article.updated_at.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting article {article_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get article")


@router.put("/{article_id}", response_model=Article)
async def update_article(
    article_id: str,
    article_update: dict,
    db: AsyncSession = Depends(get_db)
):
    """
    Update an article
    """
    try:
        result = await db.execute(
            select(DBArticle).where(DBArticle.id == article_id)
        )
        article = result.scalar_one_or_none()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        # Update fields
        if 'title' in article_update:
            article.title = article_update['title']
        if 'keywords' in article_update:
            article.keywords = article_update['keywords']
        if 'functional_area' in article_update:
            article.functional_area = article_update['functional_area']
        if 'functional_subject' in article_update:
            article.functional_subject = article_update['functional_subject']
        
        article.updated_at = datetime.utcnow()
        await db.commit()
        
        return Article(
            id=str(article.id),
            title=article.title,
            content=article.content,
            keywords=article.keywords,
            functional_area=article.functional_area,
            functional_subject=article.functional_subject,
            last_embedded_at=article.last_embedded_at.isoformat() if article.last_embedded_at else None,
            total_queries=article.total_queries,
            avg_performance_score=article.avg_performance_score,
            avg_answer_score=article.avg_answer_score,
            resolution_rate=article.resolution_rate,
            query_qualities=article.query_qualities,
            query_diagnoses=article.query_diagnoses,
            answer_labels=article.answer_labels,
            sample_queries=article.sample_queries,
            created_at=article.created_at.isoformat(),
            updated_at=article.updated_at.isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating article {article_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update article")


@router.get("/{article_id}/insights", response_model=ArticleInsights)
async def get_article_insights(
    article_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive insights for a specific article
    """
    # TODO: Implement article insights calculation
    # This would aggregate query analysis results for the specific article
    raise HTTPException(status_code=501, detail="Article insights not yet implemented")


@router.post("/{article_id}/generate-queries", response_model=APIResponse)
async def generate_test_queries_for_article(
    article_id: str,
    num_queries: int = 10,
    model: str = "gpt-3.5-turbo",
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate test queries for an article using AI
    
    This endpoint uses the existing RAG pipeline to generate realistic
    test queries that would be answered by the specified article.
    """
    try:
        # Get article content from the database
        result = await db.execute(
            select(DBArticle).where(DBArticle.id == article_id)
        )
        article = result.scalar_one_or_none()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        # For now, we'll use a placeholder content since the full article content
        # might not be stored in the database. In a real implementation, you'd
        # want to store the full article content or fetch it from the original source.
        
        # Use article title and keywords as context for query generation
        article_context = f"Title: {article.title}\n"
        if article.keywords:
            article_context += f"Keywords: {article.keywords}\n"
        if article.functional_area:
            article_context += f"Functional Area: {article.functional_area}\n"
        if article.functional_subject:
            article_context += f"Functional Subject: {article.functional_subject}\n"
        
        # Generate test queries using the RAG pipeline
        generated_queries = await rag_pipeline.generate_test_queries_for_article(
            article_text=article_context,
            model=model
        )
        
        # Limit to requested number of queries
        if len(generated_queries) > num_queries:
            generated_queries = generated_queries[:num_queries]
        
        return APIResponse(
            success=True,
            data={
                "article_id": article_id,
                "article_title": article.title,
                "generated_queries": generated_queries,
                "query_count": len(generated_queries),
                "model_used": model,
                "generated_at": datetime.utcnow().isoformat()
            },
            message=f"Successfully generated {len(generated_queries)} test queries for article '{article.title}'"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating test queries for article {article_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate test queries")


@router.post("/upload", response_model=APIResponse)
async def upload_articles_csv(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload articles from CSV file
    """
    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="File must be a CSV")
        
        # Read CSV content
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))
        
        # Validate required columns - be more flexible with column names
        required_columns = ['Id', 'Title']
        missing_columns = []
        
        # Check for exact matches first, then try case-insensitive matches
        for required_col in required_columns:
            if required_col not in df.columns:
                # Try case-insensitive match
                found = False
                for col in df.columns:
                    if col.lower() == required_col.lower():
                        # Rename column to standard format
                        df = df.rename(columns={col: required_col})
                        found = True
                        break
                if not found:
                    missing_columns.append(required_col)
        
        if missing_columns:
            raise HTTPException(
                status_code=400, 
                detail=f"Missing required columns: {missing_columns}. Available columns: {list(df.columns)}"
            )
        
        # Process articles
        articles_created = 0
        articles_updated = 0
        
        for _, row in df.iterrows():
            try:
                article_id = str(row['Id']).strip()
                if not article_id or article_id == 'nan':
                    continue
                
                # Check if article already exists
                existing = await db.execute(
                    select(DBArticle).where(DBArticle.id == article_id)
                )
                existing_article = existing.scalar_one_or_none()
                
                if existing_article:
                    # Update existing article
                    existing_article.title = str(row.get('Title', existing_article.title))
                    existing_article.keywords = str(row.get('HRHD_CCS_HRHD_Keywords__c', existing_article.keywords or ''))
                    existing_article.functional_area = str(row.get('HRHD_CCS_HRHD_HR_Functional_Area__c', existing_article.functional_area or ''))
                    existing_article.functional_subject = str(row.get('HRHD_CCS_HRHD_HR_Sub_Function__c', existing_article.functional_subject or ''))
                    existing_article.updated_at = datetime.utcnow()
                    articles_updated += 1
                else:
                    # Create new article
                    article = DBArticle(
                        id=article_id,
                        title=str(row.get('Title', f'Article {article_id}')),
                        keywords=str(row.get('HRHD_CCS_HRHD_Keywords__c', '')),
                        functional_area=str(row.get('HRHD_CCS_HRHD_HR_Functional_Area__c', 'HR Policies')),
                        functional_subject=str(row.get('HRHD_CCS_HRHD_HR_Sub_Function__c', 'General')),
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                    db.add(article)
                    articles_created += 1
                
            except Exception as e:
                logger.warning(f"Failed to process article {row.get('Id', 'unknown')}: {e}")
                continue
        
        await db.commit()
        
        return APIResponse(
            success=True,
            data={
                "filename": file.filename,
                "articles_created": articles_created,
                "articles_updated": articles_updated,
                "total_rows": len(df)
            },
            message=f"Successfully processed {articles_created} new articles and updated {articles_updated} existing articles from {file.filename}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading articles CSV: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload articles")


@router.get("/download/csv")
async def download_articles_csv(db: AsyncSession = Depends(get_db)):
    """
    Download all articles as CSV file (master knowledge base)
    """
    try:
        # Get all articles
        result = await db.execute(select(DBArticle))
        articles = result.scalars().all()
        
        # Convert to DataFrame
        data = []
        for article in articles:
            data.append({
                'Id': article.id,
                'Title': article.title,
                'Content': article.content or '',
                'HRHD_CCS_HRHD_Keywords__c': article.keywords or '',
                'HRHD_CCS_HRHD_HR_Functional_Area__c': article.functional_area or '',
                'HRHD_CCS_HRHD_HR_Sub_Function__c': article.functional_subject or '',
                'Created_At': article.created_at.isoformat() if article.created_at else '',
                'Updated_At': article.updated_at.isoformat() if article.updated_at else '',
                'Last_Embedded_At': article.last_embedded_at.isoformat() if article.last_embedded_at else '',
                'Total_Queries': article.total_queries or 0,
                'Avg_Performance_Score': article.avg_performance_score or 0.0,
                'Avg_Answer_Score': article.avg_answer_score or 0.0,
                'Resolution_Rate': article.resolution_rate or 0.0,
                'Query_Qualities': str(article.query_qualities) if article.query_qualities else '',
                'Query_Diagnoses': str(article.query_diagnoses) if article.query_diagnoses else '',
                'Answer_Labels': str(article.answer_labels) if article.answer_labels else '',
                'Sample_Queries': str(article.sample_queries) if article.sample_queries else ''
            })
        
        df = pd.DataFrame(data)
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            df.to_csv(tmp_file.name, index=False)
            tmp_file_path = tmp_file.name
        
        # Return file response
        return FileResponse(
            path=tmp_file_path,
            filename=f"master_knowledge_base_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            media_type='text/csv'
        )
        
    except Exception as e:
        logger.error(f"Error downloading articles CSV: {e}")
        raise HTTPException(status_code=500, detail="Failed to download articles")


@router.post("/{article_id}/re-embed", response_model=APIResponse)
async def re_embed_article(
    article_id: str,
    namespace: str = "knowledge-articles",
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline),
    db: AsyncSession = Depends(get_db)
):
    """
    Re-embed a specific article in the vector database
    """
    try:
        # Get article from database
        result = await db.execute(
            select(DBArticle).where(DBArticle.id == article_id)
        )
        article = result.scalar_one_or_none()
        
        if not article:
            raise HTTPException(status_code=404, detail="Article not found")
        
        # Convert to pandas Series for the RAG pipeline
        article_row = pd.Series({
            'Id': article.id,
            'Title': article.title,
            'HRHD_CCS_HRHD_Keywords__c': article.keywords or '',
            'HRHD_CCS_HRHD_HR_Functional_Area__c': article.functional_area or '',
            'HRHD_CCS_HRHD_HR_Sub_Function__c': article.functional_subject or '',
            'CleanedArticleBody': ''  # TODO: Add article content field to database
        })
        
        # Re-embed using RAG pipeline
        result = await rag_pipeline.re_embed_article(
            article_row=article_row,
            namespace=namespace
        )
        
        # Update last_embedded_at timestamp
        article.last_embedded_at = datetime.utcnow()
        article.updated_at = datetime.utcnow()
        await db.commit()
        
        return APIResponse(
            success=True,
            data=result,
            message=f"Successfully re-embedded article '{article.title}'"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error re-embedding article {article_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to re-embed article")


@router.post("/load-defaults", response_model=APIResponse)
async def load_default_articles(db: AsyncSession = Depends(get_db)):
    """
    Load default articles from query_analysis_results.csv
    """
    try:
        import subprocess
        import sys
        from pathlib import Path
        
        # Get the path to the comprehensive load script
        script_path = Path(__file__).parent.parent.parent / "scripts" / "comprehensive_load_articles.py"
        
        # Alternative paths to try
        if not script_path.exists():
            script_path = Path(__file__).parent.parent.parent.parent / "backend" / "scripts" / "comprehensive_load_articles.py"
        
        if not script_path.exists():
            script_path = Path.cwd() / "scripts" / "comprehensive_load_articles.py"
        
        if not script_path.exists():
            raise HTTPException(status_code=500, detail="Comprehensive load script not found")
        
        # Run the script
        result = subprocess.run([
            sys.executable, str(script_path)
        ], capture_output=True, text=True, cwd=script_path.parent.parent)
        
        if result.returncode != 0:
            logger.error(f"Script failed: {result.stderr}")
            raise HTTPException(status_code=500, detail=f"Failed to load default articles: {result.stderr}")
        
        # Get updated article count
        count_result = await db.execute(select(func.count(DBArticle.id)))
        total_articles = count_result.scalar()
        
        return APIResponse(
            success=True,
            data={
                "total_articles": total_articles,
                "script_output": result.stdout
            },
            message=f"Successfully loaded default articles. Total articles in database: {total_articles}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error loading default articles: {e}")
        raise HTTPException(status_code=500, detail="Failed to load default articles")
