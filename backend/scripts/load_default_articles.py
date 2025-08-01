#!/usr/bin/env python3
"""
Load Default Articles Script for KP RAG Dashboard
Extracts unique articles from query_analysis_results.csv and loads them as default articles
"""

import sys
import os
import pandas as pd
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Set
import logging
import uuid

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import engine, get_db
from app.models.database import Article as DBArticle
from sqlalchemy import text

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def extract_articles_from_query_analysis(csv_path: str) -> List[Dict[str, Any]]:
    """
    Extract unique articles from query analysis results CSV
    """
    try:
        logger.info(f"Extracting articles from {csv_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        logger.info(f"Found {len(df)} query analysis records")
        
        # Extract unique article IDs
        unique_article_ids = set()
        article_data = {}
        
        for _, row in df.iterrows():
            article_id = str(row.get('top_match_article_id', '')).strip()
            if article_id and article_id != 'nan' and article_id != '':
                unique_article_ids.add(article_id)
                
                # Store additional data if available
                if article_id not in article_data:
                    article_data[article_id] = {
                        'id': article_id,
                        'title': f"Article {article_id}",  # Default title
                        'keywords': '',
                        'functional_area': 'HR Policies',  # Default area
                        'functional_subject': 'General',
                        'query_count': 0,
                        'avg_score': 0.0
                    }
                
                # Count queries for this article
                article_data[article_id]['query_count'] += 1
                
                # Track average score
                score = float(row.get('top_score', 0.0))
                if score > 0:
                    current_avg = article_data[article_id]['avg_score']
                    current_count = article_data[article_id]['query_count']
                    article_data[article_id]['avg_score'] = (current_avg * (current_count - 1) + score) / current_count
        
        logger.info(f"Extracted {len(unique_article_ids)} unique articles")
        return list(article_data.values())
        
    except Exception as e:
        logger.error(f"Error extracting articles: {e}")
        raise


async def load_default_articles(articles_data: List[Dict[str, Any]]) -> int:
    """
    Load default articles into the database
    """
    try:
        logger.info(f"Loading {len(articles_data)} default articles into database")
        
        async for db in get_db():
            loaded_count = 0
            
            for article_info in articles_data:
                try:
                    # Check if article already exists
                    result = await db.execute(
                        text("SELECT id FROM articles WHERE id = :article_id"),
                        {"article_id": article_info['id']}
                    )
                    if result.fetchone():
                        logger.debug(f"Article {article_info['id']} already exists, skipping")
                        continue
                    
                    # Create new article
                    article = DBArticle(
                        id=article_info['id'],
                        title=article_info['title'],
                        keywords=article_info['keywords'],
                        functional_area=article_info['functional_area'],
                        functional_subject=article_info['functional_subject'],
                        total_queries=article_info['query_count'],
                        avg_performance_score=article_info['avg_score'],
                        created_at=datetime.utcnow(),
                        updated_at=datetime.utcnow()
                    )
                    
                    db.add(article)
                    loaded_count += 1
                    
                    if loaded_count % 50 == 0:
                        logger.info(f"Loaded {loaded_count} articles...")
                        
                except Exception as e:
                    logger.error(f"Error loading article {article_info['id']}: {e}")
                    continue
            
            await db.commit()
            logger.info(f"Successfully loaded {loaded_count} default articles")
            return loaded_count
            
    except Exception as e:
        logger.error(f"Error loading default articles: {e}")
        raise


async def main():
    """
    Main function to load default articles
    """
    logger.info("Starting default articles load...")
    
    # Define file path
    query_analysis_csv = backend_dir / "query_analysis_results.csv"
    
    try:
        if not query_analysis_csv.exists():
            logger.error(f"Query analysis CSV not found at {query_analysis_csv}")
            sys.exit(1)
        
        # Extract articles from query analysis
        articles_data = await extract_articles_from_query_analysis(str(query_analysis_csv))
        
        if not articles_data:
            logger.warning("No articles found in query analysis data")
            return
        
        # Load articles into database
        loaded_count = await load_default_articles(articles_data)
        
        logger.info(f"🎉 Successfully loaded {loaded_count} default articles!")
        
    except Exception as e:
        logger.error(f"❌ Default articles load failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main()) 