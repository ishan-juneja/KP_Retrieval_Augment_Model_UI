#!/usr/bin/env python3
"""
Add sample data to the database for enhanced analytics testing
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from datetime import datetime, timedelta
import random
import uuid
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.database import QueryAnalysisResult

def add_sample_data():
    """Add sample query analysis data to the database"""
    
    # Sample queries based on HR topics
    sample_queries = [
        "What is the leave accrual audit process?",
        "How do I process IVR callbacks?",
        "What are the VHT cutoff times?",
        "How do I handle leave accrual requests?",
        "What are the quick codes for pay leave?",
        "How do I process leave escalations?",
        "What is the hold-resolved case status?",
        "How do I handle San Francisco health care payments?",
        "What are the MRA requirements?",
        "How do I process benefit plan information?",
        "What are the IVR callback procedures?",
        "How do I route cases for leave accrual?",
        "What are the WAM processes?",
        "How do I handle escalation cases?",
        "What are the SF health care requirements?",
        "How do I process payment confirmations?",
        "What are the benefit delivery processes?",
        "How do I handle employee inquiries?",
        "What are the case routing procedures?",
        "How do I process leave requests?"
    ]
    
    # Sample article IDs
    sample_articles = [
        "ka03j000000F4xpAAC",
        "ka03j000000F6dDAAS", 
        "ka03j000000Y3MtAAK",
        "ka06e000000x8geAAA",
        "ka03j000000F4xpAAC",
        "ka03j000000F6dDAAS",
        "ka03j000000Y3MtAAK",
        "ka06e000000x8geAAA"
    ]
    
    # Sample diagnoses
    diagnoses = ['resolved', 'unclear_query', 'partial_match', 'no_match', 'requires_escalation']
    
    # Sample qualities
    qualities = ['high', 'medium', 'low']
    
    # Sample labels
    labels = ['YES', 'PARTIAL', 'NO']
    
    try:
        db = SessionLocal()
        
        # Check if we already have data
        existing_count = db.query(QueryAnalysisResult).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} records. Skipping data import.")
            return
        
        # Create sample data
        base_date = datetime.now() - timedelta(days=30)
        records_to_add = []
        
        for i in range(500):  # Create 500 sample records
            # Random query
            query = random.choice(sample_queries)
            
            # Random article match
            article = random.choice(sample_articles)
            
            # Realistic scores
            top_score = random.uniform(0.6, 0.95)
            avg_score = top_score - random.uniform(0.05, 0.15)
            answer_score = random.uniform(0.5, 0.9)
            
            # Random diagnosis and quality
            diagnosis = random.choice(diagnoses)
            quality = random.choice(qualities)
            label = random.choice(labels)
            
            # Random timestamp within last 30 days
            timestamp = base_date + timedelta(
                days=random.randint(0, 30),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            # Create record
            record = QueryAnalysisResult(
                id=str(uuid.uuid4()),
                query_id=f"query_{i+1:04d}",
                user_query=query,
                top_score=round(top_score, 3),
                avg_score=round(avg_score, 3),
                top_match_article_id=article,
                top_match_segment_type='article',
                retrieved_segments=[{'text': 'Sample segment text', 'score': top_score}],
                retrieved_article_ids=[article],
                matched_score_threshold=top_score > 0.7,
                answer_provided=True,
                llm_answer=f"Based on the knowledge base, {query.lower()} involves...",
                query_quality=quality,
                query_diagnosis=diagnosis,
                answer_score=round(answer_score, 3),
                answer_label=label,
                kb_recommendation=f"Recommendation for {query}",
                created_at=timestamp,
                updated_at=timestamp
            )
            
            records_to_add.append(record)
        
        # Add all records
        db.add_all(records_to_add)
        db.commit()
        
        print(f"Successfully added {len(records_to_add)} sample records to the database")
        
    except Exception as e:
        print(f"Error adding sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_sample_data() 