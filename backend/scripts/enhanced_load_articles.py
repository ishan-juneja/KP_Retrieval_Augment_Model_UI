#!/usr/bin/env python3
"""
Enhanced Load Articles Script for KP RAG Dashboard
Extracts rich article data from query_analysis_results.csv with full field mapping
for data analysis and analytics dashboard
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
import re
from collections import defaultdict

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.core.database import engine, get_db
from app.models.database import Article as DBArticle
from sqlalchemy import text

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_topic_from_queries(queries: List[str]) -> Dict[str, str]:
    """
    Extract topic and subtopic from a list of queries
    """
    # Common HR topics and their keywords
    topic_keywords = {
        'Vacation & Time Off': ['vacation', 'time off', 'days off', 'holiday', 'blackout', 'carry over'],
        'Sick Leave': ['sick leave', 'sick days', 'illness', 'medical'],
        'Maternity Leave': ['maternity', 'pregnancy', 'parental', 'baby'],
        'Bereavement Leave': ['bereavement', 'funeral', 'death', 'grieving'],
        'Leave Management': ['leave', 'request', 'approval', 'process', 'documentation'],
        'Benefits': ['benefits', 'coverage', 'insurance', 'health'],
        'Pay & Compensation': ['pay', 'salary', 'compensation', 'overtime', 'bonus'],
        'Employee Records': ['records', 'information', 'update', 'personal'],
        'General HR': ['policy', 'procedure', 'guidelines', 'rules']
    }
    
    # Count topic matches
    topic_counts = defaultdict(int)
    for query in queries:
        query_lower = query.lower()
        for topic, keywords in topic_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                topic_counts[topic] += 1
    
    # Get primary topic
    primary_topic = max(topic_counts.items(), key=lambda x: x[1])[0] if topic_counts else 'General HR'
    
    # Extract subtopic from most common query pattern
    if queries:
        most_common_query = max(queries, key=queries.count)
        # Extract key terms for subtopic
        words = re.findall(r'\b\w+\b', most_common_query.lower())
        # Filter out common words
        stop_words = {'what', 'is', 'the', 'how', 'do', 'i', 'can', 'are', 'there', 'my', 'when', 'where', 'why', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        key_words = [word for word in words if word not in stop_words and len(word) > 3]
        subtopic = ' '.join(key_words[:3]).title() if key_words else 'General'
    else:
        subtopic = 'General'
    
    return {
        'primary_topic': primary_topic,
        'subtopic': subtopic
    }


def generate_article_title(article_id: str, queries: List[str]) -> str:
    """
    Generate a meaningful article title based on the queries
    """
    if not queries:
        return f"Article {article_id}"
    
    # Get the most common query pattern
    most_common_query = max(queries, key=queries.count)
    
    # Extract key terms and create a title
    # Remove question words and common words
    title = most_common_query.replace('What is the ', '').replace('How do I ', '').replace('Can I ', '')
    title = title.replace('?', '').strip()
    
    # Capitalize properly
    title = title.title()
    
    # If title is too long, truncate it
    if len(title) > 100:
        title = title[:97] + "..."
    
    return title if title else f"Article {article_id}"


def extract_article_content(queries: List[str], llm_answers: List[str]) -> str:
    """
    Generate article content based on queries and LLM answers
    """
    if not queries:
        return ""
    
    # Get the most relevant query and answer
    most_common_query = max(queries, key=queries.count)
    
    # Find corresponding LLM answer
    corresponding_answer = ""
    for i, query in enumerate(queries):
        if query == most_common_query and i < len(llm_answers):
            corresponding_answer = llm_answers[i]
            break
    
    # Create content
    content_parts = []
    content_parts.append(f"Topic: {most_common_query}")
    
    if corresponding_answer and corresponding_answer != "This is a sample answer for query X.":
        content_parts.append(f"\nAnswer: {corresponding_answer}")
    
    # Add related queries
    if len(queries) > 1:
        content_parts.append(f"\nRelated Questions:")
        for query in queries[:5]:  # Limit to 5 related questions
            if query != most_common_query:
                content_parts.append(f"- {query}")
    
    return "\n".join(content_parts)


async def extract_enhanced_articles_from_query_analysis(csv_path: str) -> List[Dict[str, Any]]:
    """
    Extract enhanced articles from query analysis results CSV with full field mapping
    """
    try:
        logger.info(f"Extracting enhanced articles from {csv_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        logger.info(f"Found {len(df)} query analysis records")
        
        # Group by article ID to aggregate data
        article_groups = df.groupby('top_match_article_id')
        
        articles_data = []
        
        for article_id, group in article_groups:
            if pd.isna(article_id) or article_id == '':
                continue
                
            article_id = str(article_id).strip()
            
            # Extract all queries for this article
            queries = group['user_query'].tolist()
            llm_answers = group['llm_answer'].tolist()
            
            # Extract topics and subtopics
            topic_info = extract_topic_from_queries(queries)
            
            # Generate meaningful title and content
            title = generate_article_title(article_id, queries)
            content = extract_article_content(queries, llm_answers)
            
            # Calculate performance metrics
            top_scores = group['top_score'].dropna().tolist()
            avg_scores = group['avg_score'].dropna().tolist()
            answer_scores = group['answer_score'].dropna().tolist()
            
            # Calculate aggregated metrics
            avg_top_score = sum(top_scores) / len(top_scores) if top_scores else 0.0
            avg_answer_score = sum(answer_scores) / len(answer_scores) if answer_scores else 0.0
            
            # Extract query quality and diagnosis patterns
            query_qualities = group['query_quality'].dropna().tolist()
            query_diagnoses = group['query_diagnosis'].dropna().tolist()
            answer_labels = group['answer_label'].dropna().tolist()
            
            # Calculate resolution rate
            resolved_count = sum(1 for label in answer_labels if label in ['YES', 'PARTIAL'])
            resolution_rate = (resolved_count / len(answer_labels)) if answer_labels else 0.0
            
            # Extract common keywords from queries
            all_query_text = ' '.join(queries).lower()
            # Extract meaningful keywords (3+ characters, not common words)
            words = re.findall(r'\b\w{3,}\b', all_query_text)
            stop_words = {'what', 'this', 'that', 'with', 'have', 'will', 'from', 'they', 'know', 'want', 'need', 'when', 'where', 'here', 'there', 'some', 'very', 'just', 'only', 'also', 'than', 'then', 'more', 'most', 'over', 'under', 'into', 'onto', 'upon', 'within', 'without', 'against', 'among', 'between', 'during', 'before', 'after', 'above', 'below', 'behind', 'beneath', 'beside', 'beyond', 'inside', 'outside', 'through', 'throughout', 'toward', 'towards', 'until', 'while', 'because', 'since', 'unless', 'although', 'though', 'whether', 'while', 'whereas', 'wherever', 'whenever', 'however', 'whatever', 'whichever', 'whoever', 'whomever', 'whose', 'whom', 'which', 'what', 'that', 'this', 'these', 'those', 'each', 'every', 'either', 'neither', 'both', 'all', 'any', 'some', 'none', 'few', 'many', 'much', 'several', 'various', 'different', 'same', 'similar', 'other', 'another', 'each', 'every', 'either', 'neither', 'both', 'all', 'any', 'some', 'none', 'few', 'many', 'much', 'several', 'various', 'different', 'same', 'similar', 'other', 'another'}
            keywords = [word for word in words if word not in stop_words]
            # Get top 10 most common keywords
            from collections import Counter
            keyword_counts = Counter(keywords)
            top_keywords = [word for word, count in keyword_counts.most_common(10)]
            keywords_text = ', '.join(top_keywords)
            
            # Create enhanced article data
            article_data = {
                'id': article_id,
                'title': title,
                'content': content,
                'keywords': keywords_text,
                'functional_area': topic_info['primary_topic'],
                'functional_subject': topic_info['subtopic'],
                'total_queries': len(queries),
                'avg_performance_score': avg_top_score,
                'avg_answer_score': avg_answer_score,
                'resolution_rate': resolution_rate,
                'query_qualities': query_qualities,
                'query_diagnoses': query_diagnoses,
                'answer_labels': answer_labels,
                'sample_queries': queries[:5],  # Store sample queries for reference
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            articles_data.append(article_data)
        
        logger.info(f"Extracted {len(articles_data)} enhanced articles with full field mapping")
        return articles_data
        
    except Exception as e:
        logger.error(f"Error extracting enhanced articles: {e}")
        raise


async def clear_existing_articles():
    """
    Clear existing articles to start fresh
    """
    try:
        logger.info("Clearing existing articles...")
        async for db in get_db():
            await db.execute(text("DELETE FROM articles"))
            await db.commit()
        logger.info("Existing articles cleared")
    except Exception as e:
        logger.error(f"Error clearing articles: {e}")
        raise


async def load_enhanced_articles(articles_data: List[Dict[str, Any]]) -> int:
    """
    Load enhanced articles into the database with full field mapping
    """
    try:
        logger.info(f"Loading {len(articles_data)} enhanced articles into database")
        
        async for db in get_db():
            loaded_count = 0
            
            for article_info in articles_data:
                try:
                    # Create new article with enhanced data
                    article = DBArticle(
                        id=article_info['id'],
                        title=article_info['title'],
                        content=article_info['content'],
                        keywords=article_info['keywords'],
                        functional_area=article_info['functional_area'],
                        functional_subject=article_info['functional_subject'],
                        total_queries=article_info['total_queries'],
                        avg_performance_score=article_info['avg_performance_score'],
                        avg_answer_score=article_info['avg_answer_score'],
                        resolution_rate=article_info['resolution_rate'],
                        query_qualities=article_info['query_qualities'],
                        query_diagnoses=article_info['query_diagnoses'],
                        answer_labels=article_info['answer_labels'],
                        sample_queries=article_info['sample_queries'],
                        created_at=article_info['created_at'],
                        updated_at=article_info['updated_at']
                    )
                    
                    db.add(article)
                    loaded_count += 1
                    
                    if loaded_count % 10 == 0:
                        logger.info(f"Loaded {loaded_count} articles...")
                        
                except Exception as e:
                    logger.error(f"Error loading article {article_info['id']}: {e}")
                    continue
            
            await db.commit()
            logger.info(f"Successfully loaded {loaded_count} enhanced articles")
            return loaded_count
            
    except Exception as e:
        logger.error(f"Error loading enhanced articles: {e}")
        raise


async def main():
    """
    Main function to load enhanced articles from query analysis CSV
    """
    try:
        logger.info("🚀 Starting Enhanced Article Loading Process")
        
        # Get the path to the query analysis CSV
        csv_path = Path(__file__).parent.parent / "query_analysis_results.csv"
        
        if not csv_path.exists():
            logger.error(f"Query analysis CSV not found at {csv_path}")
            return
        
        # Extract enhanced articles
        articles_data = await extract_enhanced_articles_from_query_analysis(str(csv_path))
        
        if not articles_data:
            logger.warning("No articles found to load")
            return
        
        # Clear existing articles
        await clear_existing_articles()
        
        # Load enhanced articles
        loaded_count = await load_enhanced_articles(articles_data)
        
        logger.info(f"✅ Enhanced article loading complete!")
        logger.info(f"📊 Summary:")
        logger.info(f"   - Total articles loaded: {loaded_count}")
        logger.info(f"   - Articles with content: {sum(1 for a in articles_data if a['content'])}")
        logger.info(f"   - Articles with keywords: {sum(1 for a in articles_data if a['keywords'])}")
        logger.info(f"   - Average queries per article: {sum(a['total_queries'] for a in articles_data) / len(articles_data):.1f}")
        logger.info(f"   - Average performance score: {sum(a['avg_performance_score'] for a in articles_data) / len(articles_data):.3f}")
        
        # Log sample articles for verification
        logger.info(f"📝 Sample Articles:")
        for i, article in enumerate(articles_data[:3]):
            logger.info(f"   {i+1}. {article['title']}")
            logger.info(f"      Topic: {article['functional_area']} > {article['functional_subject']}")
            logger.info(f"      Queries: {article['total_queries']}, Score: {article['avg_performance_score']:.3f}")
            logger.info(f"      Keywords: {article['keywords'][:50]}...")
        
    except Exception as e:
        logger.error(f"❌ Enhanced article loading failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main()) 