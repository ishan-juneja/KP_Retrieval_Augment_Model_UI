#!/usr/bin/env python3
"""
Database Migration Script for Enhanced Articles Schema
Adds new columns to support enhanced data analysis from query_analysis_results.csv
"""

import sys
import asyncio
from pathlib import Path
import logging

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import engine, get_db
from sqlalchemy import text

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate_articles_schema():
    """
    Add new columns to the articles table for enhanced data analysis
    """
    try:
        logger.info("🚀 Starting Articles Schema Migration")
        
        async for db in get_db():
            # Check if columns already exist
            check_columns_query = """
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'articles' 
            AND column_name IN ('content', 'avg_answer_score', 'resolution_rate', 'query_qualities', 'query_diagnoses', 'answer_labels', 'sample_queries')
            """
            
            result = await db.execute(text(check_columns_query))
            existing_columns = [row[0] for row in result.fetchall()]
            
            logger.info(f"Existing enhanced columns: {existing_columns}")
            
            # Add missing columns
            columns_to_add = [
                ('content', 'TEXT'),
                ('avg_answer_score', 'FLOAT'),
                ('resolution_rate', 'FLOAT'),
                ('query_qualities', 'JSONB'),
                ('query_diagnoses', 'JSONB'),
                ('answer_labels', 'JSONB'),
                ('sample_queries', 'JSONB')
            ]
            
            for column_name, column_type in columns_to_add:
                if column_name not in existing_columns:
                    logger.info(f"Adding column: {column_name} ({column_type})")
                    
                    add_column_query = f"""
                    ALTER TABLE articles 
                    ADD COLUMN {column_name} {column_type}
                    """
                    
                    await db.execute(text(add_column_query))
                    logger.info(f"✅ Added column: {column_name}")
                else:
                    logger.info(f"Column already exists: {column_name}")
            
            # Add index on functional_subject if it doesn't exist
            check_index_query = """
            SELECT indexname 
            FROM pg_indexes 
            WHERE tablename = 'articles' 
            AND indexname = 'ix_articles_functional_subject'
            """
            
            result = await db.execute(text(check_index_query))
            if not result.fetchone():
                logger.info("Adding index on functional_subject")
                add_index_query = """
                CREATE INDEX ix_articles_functional_subject ON articles (functional_subject)
                """
                await db.execute(text(add_index_query))
                logger.info("✅ Added index on functional_subject")
            else:
                logger.info("Index on functional_subject already exists")
            
            await db.commit()
            logger.info("✅ Schema migration completed successfully")
            
    except Exception as e:
        logger.error(f"❌ Schema migration failed: {e}")
        raise


async def verify_migration():
    """
    Verify that all new columns were added successfully
    """
    try:
        logger.info("🔍 Verifying migration...")
        
        async for db in get_db():
            # Check all columns in the articles table
            check_columns_query = """
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'articles' 
            ORDER BY ordinal_position
            """
            
            result = await db.execute(text(check_columns_query))
            columns = result.fetchall()
            
            logger.info("📋 Current articles table schema:")
            for column_name, data_type in columns:
                logger.info(f"   - {column_name}: {data_type}")
            
            # Check for required columns
            required_columns = [
                'id', 'title', 'content', 'keywords', 'functional_area', 'functional_subject',
                'total_queries', 'avg_performance_score', 'avg_answer_score', 'resolution_rate',
                'query_qualities', 'query_diagnoses', 'answer_labels', 'sample_queries',
                'last_embedded_at', 'created_at', 'updated_at'
            ]
            
            existing_columns = [col[0] for col in columns]
            missing_columns = [col for col in required_columns if col not in existing_columns]
            
            if missing_columns:
                logger.error(f"❌ Missing columns: {missing_columns}")
                return False
            else:
                logger.info("✅ All required columns are present")
                return True
                
    except Exception as e:
        logger.error(f"❌ Verification failed: {e}")
        return False


async def main():
    """
    Main migration function
    """
    try:
        logger.info("🚀 Starting Enhanced Articles Schema Migration")
        
        # Run the migration
        await migrate_articles_schema()
        
        # Verify the migration
        success = await verify_migration()
        
        if success:
            logger.info("✅ Migration completed successfully!")
            logger.info("📊 The articles table now supports:")
            logger.info("   - Enhanced content from queries and answers")
            logger.info("   - Performance metrics (avg_answer_score, resolution_rate)")
            logger.info("   - Query analysis data (qualities, diagnoses, labels)")
            logger.info("   - Sample queries for reference")
            logger.info("   - Proper indexing for data analysis")
        else:
            logger.error("❌ Migration verification failed")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main()) 