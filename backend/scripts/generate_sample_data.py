#!/usr/bin/env python3
"""
Generate Sample Data Script
Creates sample query analysis data for testing and demonstration
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uuid
import random
from pathlib import Path

def generate_sample_query_analysis(num_records: int = 1000) -> pd.DataFrame:
    """Generate sample query analysis data"""
    
    # Sample queries
    sample_queries = [
        "What is the vacation policy?",
        "How do I request time off?",
        "What are the sick leave benefits?",
        "How many vacation days do I get?",
        "Can I carry over unused vacation?",
        "What is the approval process for leave?",
        "How do I check my vacation balance?",
        "What happens to my vacation when I leave?",
        "Are there blackout dates for vacation?",
        "How far in advance do I need to request vacation?",
        "What is the maternity leave policy?",
        "How do I report sick leave?",
        "What documentation is needed for leave?",
        "Can I take unpaid leave?",
        "What is the bereavement leave policy?"
    ]
    
    # Sample diagnoses and qualities
    diagnoses = ['resolved', 'unclear_query', 'kb_missing', 'both_possible', 'hallucination', 'uncertain']
    qualities = ['well_structured_query', 'unstructured_query', 'vague_query', 'general_conversation']
    answer_labels = ['YES', 'PARTIAL', 'NO']
    
    data = []
    
    for i in range(num_records):
        # Generate random scores
        top_score = np.random.normal(0.75, 0.15)
        top_score = max(0.0, min(1.0, top_score))
        
        avg_score = top_score - np.random.uniform(0.0, 0.2)
        avg_score = max(0.0, min(1.0, avg_score))
        
        answer_score = np.random.normal(0.70, 0.20)
        answer_score = max(0.0, min(1.0, answer_score))
        
        # Generate random date within last 30 days
        days_ago = np.random.randint(0, 30)
        created_date = datetime.now() - timedelta(days=days_ago)
        
        # Determine diagnosis based on scores
        if top_score > 0.8 and answer_score > 0.7:
            diagnosis = 'resolved'
        elif top_score < 0.5:
            diagnosis = 'kb_missing'
        elif answer_score < 0.5:
            diagnosis = 'hallucination'
        else:
            diagnosis = random.choice(diagnoses)
        
        # Determine answer label based on scores
        if answer_score > 0.8:
            answer_label = 'YES'
        elif answer_score > 0.5:
            answer_label = 'PARTIAL'
        else:
            answer_label = 'NO'
        
        record = {
            'id': str(uuid.uuid4()),
            'query_id': f"Q{i+1:04d}",
            'user_query': random.choice(sample_queries),
            'top_score': round(top_score, 3),
            'avg_score': round(avg_score, 3),
            'top_match_article_id': f"article_{random.randint(1, 50):03d}",
            'top_match_segment_type': random.choice(['title', 'body', 'keywords']),
            'matched_score_threshold': top_score > 0.7,
            'answer_provided': answer_score > 0.3,
            'llm_answer': f"This is a sample answer for query {i+1}.",
            'query_quality': random.choice(qualities),
            'query_diagnosis': diagnosis,
            'answer_score': round(answer_score, 3),
            'answer_label': answer_label,
            'kb_recommendation': f"Sample recommendation for improving article {random.randint(1, 50)}",
            'created_at': created_date.isoformat(),
            'updated_at': created_date.isoformat()
        }
        
        data.append(record)
    
    return pd.DataFrame(data)

def main():
    """Generate and save sample data"""
    print("Generating sample query analysis data...")
    
    # Generate data
    df = generate_sample_query_analysis(1000)
    
    # Save to CSV
    output_path = Path(__file__).parent.parent / "query_analysis_results.csv"
    df.to_csv(output_path, index=False)
    
    print(f"✅ Generated {len(df)} sample records")
    print(f"✅ Saved to {output_path}")
    
    # Print summary statistics
    print("\n📊 Sample Data Summary:")
    print(f"Total records: {len(df)}")
    print(f"Date range: {df['created_at'].min()} to {df['created_at'].max()}")
    print(f"Average top score: {df['top_score'].mean():.3f}")
    print(f"Average answer score: {df['answer_score'].mean():.3f}")
    print(f"Resolved queries: {(df['query_diagnosis'] == 'resolved').sum()} ({(df['query_diagnosis'] == 'resolved').mean()*100:.1f}%)")

if __name__ == "__main__":
    main() 