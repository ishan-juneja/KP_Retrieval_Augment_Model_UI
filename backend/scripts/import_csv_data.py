#!/usr/bin/env python3
"""
CSV Data Import Script for KP RAG Dashboard
Imports articles and query analysis data from CSV files into the database
"""

import sys
import os
import pandas as pd
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import logging
import uuid

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import engine, get_db
from app.models.database import (
    Article as DBArticle,
    QueryAnalysisResult as DBQueryAnalysisResult,
    ChatSession as DBChatSession,
    ChatMessage as DBChatMessage
)
from app.models.schemas import QueryQuality, QueryDiagnosis, AnswerLabel
from sqlalchemy import text

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def import_articles_from_csv(csv_path: str) -> int:
    """
    Import articles from CSV file into the database
    """
    try:
        logger.info(f"Importing articles from {csv_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        logger.info(f"Found {len(df)} articles in CSV")
        
        # Get database session
        async for db in get_db():
            imported_count = 0
            
            for _, row in df.iterrows():
                try:
                    # Check if article already exists
                    result = await db.execute(
                        text("SELECT id FROM articles WHERE id = :article_id"),
                        {"article_id": str(row['Id'])}
                    )
                    if result.fetchone():
                        logger.debug(f"Article {row['Id']} already exists, skipping")
                        continue
                    
                    # Create new article
                    article = DBArticle(
                        id=str(row['Id']),
                        title=str(row.get('Title', '')),
                        keywords=str(row.get('HRHD_CCS_HRHD_Keywords__c', '')),
                        functional_area=str(row.get('HRHD_CCS_HRHD_HR_Functional_Area__c', '')),
                        functional_subject=str(row.get('HRHD_CCS_HRHD_HR_Sub_Function__c', '')),
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                    
                    db.add(article)
                    imported_count += 1
                    
                    if imported_count % 100 == 0:
                        logger.info(f"Imported {imported_count} articles...")
                        
                except Exception as e:
                    logger.error(f"Error importing article {row.get('Id', 'unknown')}: {e}")
                    continue
            
            await db.commit()
            logger.info(f"Successfully imported {imported_count} articles")
            return imported_count
            
    except Exception as e:
        logger.error(f"Error importing articles: {e}")
        raise


async def import_query_analysis_from_csv(csv_path: str) -> int:
    """
    Import query analysis results from CSV file into the database
    """
    try:
        logger.info(f"Importing query analysis from {csv_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        logger.info(f"Found {len(df)} query analysis records in CSV")
        
        # Get database session
        async for db in get_db():
            imported_count = 0
            
            for _, row in df.iterrows():
                try:
                    # Check if record already exists
                    result = await db.execute(
                        text("SELECT id FROM query_analysis_results WHERE query_id = :query_id"),
                        {"query_id": str(row['query_id'])}
                    )
                    if result.fetchone():
                        logger.debug(f"Query analysis {row['query_id']} already exists, skipping")
                        continue
                    
                    # Parse diagnosis and quality
                    diagnosis = row.get('query_diagnosis', 'uncertain')
                    quality = row.get('query_quality', 'general_conversation')
                    answer_label = row.get('answer_label', 'NO')
                    
                    # Create new query analysis result
                    analysis_result = DBQueryAnalysisResult(
                        id=str(row.get('id', f"qa_{row['query_id']}")),
                        query_id=str(row['query_id']),
                        user_query=str(row['user_query']),
                        top_score=float(row.get('top_score', 0.0)),
                        avg_score=float(row.get('avg_score', 0.0)),
                        top_match_article_id=str(row.get('top_match_article_id', '')),
                        top_match_segment_type=str(row.get('top_match_segment_type', '')),
                        retrieved_segments=[],
                        retrieved_article_ids=[],
                        matched_score_threshold=bool(row.get('matched_score_threshold', False)),
                        answer_provided=bool(row.get('answer_provided', False)),
                        llm_answer=str(row.get('llm_answer', '')),
                        query_quality=quality,
                        query_diagnosis=diagnosis,
                        answer_score=float(row.get('answer_score', 0.0)),
                        answer_label=answer_label,
                        kb_recommendation=str(row.get('kb_recommendation', '')),
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                    
                    db.add(analysis_result)
                    imported_count += 1
                    
                    if imported_count % 100 == 0:
                        logger.info(f"Imported {imported_count} query analysis records...")
                        
                except Exception as e:
                    logger.error(f"Error importing query analysis {row.get('query_id', 'unknown')}: {e}")
                    continue
            
            await db.commit()
            logger.info(f"Successfully imported {imported_count} query analysis records")
            return imported_count
            
    except Exception as e:
        logger.error(f"Error importing query analysis: {e}")
        raise


async def create_sample_chat_sessions() -> int:
    """
    Create sample chat sessions for demonstration
    """
    try:
        logger.info("Creating sample chat sessions")
        
        async for db in get_db():
            # Create a few sample sessions with proper UUIDs
            sessions = [
                DBChatSession(
                    id=str(uuid.uuid4()),
                    session_name="Vacation Policy Discussion",
                    user_id="user_001",
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                ),
                DBChatSession(
                    id=str(uuid.uuid4()), 
                    session_name="Sick Leave Questions",
                    user_id="user_002",
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                ),
                DBChatSession(
                    id=str(uuid.uuid4()),
                    session_name="Benefits Overview",
                    user_id="user_003", 
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
            ]
            
            for session in sessions:
                db.add(session)
            
            await db.commit()
            logger.info(f"Created {len(sessions)} sample chat sessions")
            return len(sessions)
            
    except Exception as e:
        logger.error(f"Error creating chat sessions: {e}")
        raise


async def main():
    """
    Main import function
    """
    logger.info("Starting CSV data import...")
    
    # Define file paths
    articles_csv = backend_dir.parent / "KP_RAG" / "Knowledge_Handling" / "articles_export_cleaned.csv"
    query_analysis_csv = backend_dir / "query_analysis_results.csv"
    
    try:
        # Import articles
        if articles_csv.exists():
            articles_imported = await import_articles_from_csv(str(articles_csv))
            logger.info(f"✅ Imported {articles_imported} articles")
        else:
            logger.warning(f"Articles CSV not found at {articles_csv}")
        
        # Import query analysis
        if query_analysis_csv.exists():
            analysis_imported = await import_query_analysis_from_csv(str(query_analysis_csv))
            logger.info(f"✅ Imported {analysis_imported} query analysis records")
        else:
            logger.warning(f"Query analysis CSV not found at {query_analysis_csv}")
        
        # Create sample chat sessions
        sessions_created = await create_sample_chat_sessions()
        logger.info(f"✅ Created {sessions_created} sample chat sessions")
        
        logger.info("🎉 Data import completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Data import failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main()) 