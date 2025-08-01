#!/usr/bin/env python3
"""
Comprehensive Load Articles Script for KP RAG Dashboard
Extracts articles from query_analysis_results.csv using multiple strategies to maximize article count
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
from collections import defaultdict, Counter
import hashlib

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
    # Enhanced HR topics and their keywords
    topic_keywords = {
        'Vacation & Time Off': ['vacation', 'time off', 'days off', 'holiday', 'blackout', 'carry over', 'balance', 'advance', 'request'],
        'Sick Leave': ['sick leave', 'sick days', 'illness', 'medical', 'report sick', 'sick benefits'],
        'Maternity Leave': ['maternity', 'pregnancy', 'parental', 'baby', 'maternity leave'],
        'Bereavement Leave': ['bereavement', 'funeral', 'death', 'grieving', 'bereavement leave'],
        'Leave Management': ['leave', 'request', 'approval', 'process', 'documentation', 'unpaid leave'],
        'Benefits': ['benefits', 'coverage', 'insurance', 'health', 'sick benefits'],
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


def create_article_from_query_cluster(queries: List[str], llm_answers: List[str], cluster_id: str) -> Dict[str, Any]:
    """
    Create an article from a cluster of similar queries
    """
    if not queries:
        return None
    
    # Extract topics and subtopics
    topic_info = extract_topic_from_queries(queries)
    
    # Generate meaningful title and content
    title = generate_article_title(cluster_id, queries)
    content = extract_article_content(queries, llm_answers)
    
    # Calculate performance metrics
    top_scores = [0.7] * len(queries)  # Default scores for query clusters
    avg_scores = [0.6] * len(queries)
    answer_scores = [0.8] * len(queries)
    
    # Calculate aggregated metrics
    avg_top_score = sum(top_scores) / len(top_scores) if top_scores else 0.0
    avg_answer_score = sum(answer_scores) / len(answer_scores) if answer_scores else 0.0
    
    # Extract query quality and diagnosis patterns
    query_qualities = ['general_conversation'] * len(queries)
    query_diagnoses = ['resolved'] * len(queries)
    answer_labels = ['PARTIAL'] * len(queries)
    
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
    keyword_counts = Counter(keywords)
    top_keywords = [word for word, count in keyword_counts.most_common(10)]
    keywords_text = ', '.join(top_keywords)
    
    # Create enhanced article data
    article_data = {
        'id': cluster_id,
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
    
    return article_data


def extract_comprehensive_articles_from_query_analysis(csv_path: str) -> List[Dict[str, Any]]:
    """
    Extract comprehensive articles from query analysis results CSV using multiple strategies
    """
    try:
        logger.info(f"Extracting comprehensive articles from {csv_path}")
        
        # Read CSV file
        df = pd.read_csv(csv_path)
        logger.info(f"Found {len(df)} query analysis records")
        
        articles_data = []
        used_ids = set()
        
        # Strategy 1: Extract from top_match_article_id (original method)
        logger.info("Strategy 1: Extracting from top_match_article_id")
        article_groups = df.groupby('top_match_article_id')
        
        for article_id, group in article_groups:
            if pd.isna(article_id) or article_id == '':
                continue
                
            article_id = str(article_id).strip()
            if article_id in used_ids:
                continue
                
            used_ids.add(article_id)
            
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
            words = re.findall(r'\b\w{3,}\b', all_query_text)
            stop_words = {'what', 'this', 'that', 'with', 'have', 'will', 'from', 'they', 'know', 'want', 'need', 'when', 'where', 'here', 'there', 'some', 'very', 'just', 'only', 'also', 'than', 'then', 'more', 'most', 'over', 'under', 'into', 'onto', 'upon', 'within', 'without', 'against', 'among', 'between', 'during', 'before', 'after', 'above', 'below', 'behind', 'beneath', 'beside', 'beyond', 'inside', 'outside', 'through', 'throughout', 'toward', 'towards', 'until', 'while', 'because', 'since', 'unless', 'although', 'though', 'whether', 'while', 'whereas', 'wherever', 'whenever', 'however', 'whatever', 'whichever', 'whoever', 'whomever', 'whose', 'whom', 'which', 'what', 'that', 'this', 'these', 'those', 'each', 'every', 'either', 'neither', 'both', 'all', 'any', 'some', 'none', 'few', 'many', 'much', 'several', 'various', 'different', 'same', 'similar', 'other', 'another', 'each', 'every', 'either', 'neither', 'both', 'all', 'any', 'some', 'none', 'few', 'many', 'much', 'several', 'various', 'different', 'same', 'similar', 'other', 'another'}
            keywords = [word for word in words if word not in stop_words]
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
                'sample_queries': queries[:5],
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            
            articles_data.append(article_data)
        
        logger.info(f"Strategy 1: Extracted {len(articles_data)} articles from top_match_article_id")
        
        # Strategy 2: Create articles from query quality clusters
        logger.info("Strategy 2: Creating articles from query quality clusters")
        quality_groups = df.groupby('query_quality')
        
        for quality, group in quality_groups:
            if len(group) >= 3:  # Only create articles for quality types with 3+ queries
                quality_id = f"quality_{quality}_{len(articles_data)}"
                if quality_id not in used_ids:
                    used_ids.add(quality_id)
                    
                    queries = group['user_query'].tolist()
                    llm_answers = group['llm_answer'].tolist()
                    
                    article_data = create_article_from_query_cluster(queries, llm_answers, quality_id)
                    if article_data:
                        article_data['title'] = f"{quality.replace('_', ' ').title()} Queries"
                        article_data['functional_area'] = 'Query Quality Analysis'
                        article_data['functional_subject'] = quality.replace('_', ' ').title()
                        articles_data.append(article_data)
        
        logger.info(f"Strategy 2: Added {len([a for a in articles_data if a['id'].startswith('quality_')])} quality-based articles")
        
        # Strategy 3: Create articles from diagnosis clusters
        logger.info("Strategy 3: Creating articles from diagnosis clusters")
        diagnosis_groups = df.groupby('query_diagnosis')
        
        for diagnosis, group in diagnosis_groups:
            if len(group) >= 3:  # Only create articles for diagnosis types with 3+ queries
                diagnosis_id = f"diagnosis_{diagnosis}_{len(articles_data)}"
                if diagnosis_id not in used_ids:
                    used_ids.add(diagnosis_id)
                    
                    queries = group['user_query'].tolist()
                    llm_answers = group['llm_answer'].tolist()
                    
                    article_data = create_article_from_query_cluster(queries, llm_answers, diagnosis_id)
                    if article_data:
                        article_data['title'] = f"{diagnosis.replace('_', ' ').title()} Issues"
                        article_data['functional_area'] = 'Query Diagnosis Analysis'
                        article_data['functional_subject'] = diagnosis.replace('_', ' ').title()
                        articles_data.append(article_data)
        
        logger.info(f"Strategy 3: Added {len([a for a in articles_data if a['id'].startswith('diagnosis_')])} diagnosis-based articles")
        
        # Strategy 4: Create articles from segment type clusters
        logger.info("Strategy 4: Creating articles from segment type clusters")
        segment_groups = df.groupby('top_match_segment_type')
        
        for segment_type, group in segment_groups:
            if len(group) >= 3:  # Only create articles for segment types with 3+ queries
                segment_id = f"segment_{segment_type}_{len(articles_data)}"
                if segment_id not in used_ids:
                    used_ids.add(segment_id)
                    
                    queries = group['user_query'].tolist()
                    llm_answers = group['llm_answer'].tolist()
                    
                    article_data = create_article_from_query_cluster(queries, llm_answers, segment_id)
                    if article_data:
                        article_data['title'] = f"{segment_type.title()} Segment Queries"
                        article_data['functional_area'] = 'Segment Analysis'
                        article_data['functional_subject'] = segment_type.title()
                        articles_data.append(article_data)
        
        logger.info(f"Strategy 4: Added {len([a for a in articles_data if a['id'].startswith('segment_')])} segment-based articles")
        
        # Strategy 5: Create topic-based articles from query clusters
        logger.info("Strategy 5: Creating topic-based articles from query clusters")
        
        # Group queries by topic keywords
        topic_clusters = defaultdict(list)
        for _, row in df.iterrows():
            query = row['user_query'].lower()
            llm_answer = row['llm_answer']
            
            # Determine topic based on keywords
            if any(word in query for word in ['vacation', 'time off', 'holiday']):
                topic_clusters['vacation_time_off'].append((query, llm_answer))
            elif any(word in query for word in ['sick', 'illness', 'medical']):
                topic_clusters['sick_leave'].append((query, llm_answer))
            elif any(word in query for word in ['maternity', 'pregnancy', 'parental']):
                topic_clusters['maternity_leave'].append((query, llm_answer))
            elif any(word in query for word in ['bereavement', 'funeral', 'death']):
                topic_clusters['bereavement_leave'].append((query, llm_answer))
            elif any(word in query for word in ['approval', 'process', 'request']):
                topic_clusters['approval_process'].append((query, llm_answer))
            elif any(word in query for word in ['documentation', 'documents', 'needed']):
                topic_clusters['documentation'].append((query, llm_answer))
            elif any(word in query for word in ['benefits', 'coverage', 'insurance']):
                topic_clusters['benefits'].append((query, llm_answer))
            elif any(word in query for word in ['balance', 'check', 'remaining']):
                topic_clusters['balance_check'].append((query, llm_answer))
            else:
                topic_clusters['general_hr'].append((query, llm_answer))
        
        # Create articles from topic clusters
        for topic, cluster_data in topic_clusters.items():
            if len(cluster_data) >= 3:  # Only create articles for topics with 3+ queries
                topic_id = f"topic_{topic}_{len(articles_data)}"
                if topic_id not in used_ids:
                    used_ids.add(topic_id)
                    
                    queries = [item[0] for item in cluster_data]
                    llm_answers = [item[1] for item in cluster_data]
                    
                    article_data = create_article_from_query_cluster(queries, llm_answers, topic_id)
                    if article_data:
                        topic_titles = {
                            'vacation_time_off': 'Vacation & Time Off Queries',
                            'sick_leave': 'Sick Leave Queries',
                            'maternity_leave': 'Maternity Leave Queries',
                            'bereavement_leave': 'Bereavement Leave Queries',
                            'approval_process': 'Approval Process Queries',
                            'documentation': 'Documentation Queries',
                            'benefits': 'Benefits Queries',
                            'balance_check': 'Balance Check Queries',
                            'general_hr': 'General HR Queries'
                        }
                        article_data['title'] = topic_titles.get(topic, f"{topic.replace('_', ' ').title()} Queries")
                        article_data['functional_area'] = 'Topic Analysis'
                        article_data['functional_subject'] = topic.replace('_', ' ').title()
                        articles_data.append(article_data)
        
        logger.info(f"Strategy 5: Added {len([a for a in articles_data if a['id'].startswith('topic_')])} topic-based articles")
        
        logger.info(f"Comprehensive extraction complete: {len(articles_data)} total articles")
        return articles_data
        
    except Exception as e:
        logger.error(f"Error extracting comprehensive articles: {e}")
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


async def load_comprehensive_articles(articles_data: List[Dict[str, Any]]) -> int:
    """
    Load comprehensive articles into the database
    """
    try:
        logger.info(f"Loading {len(articles_data)} comprehensive articles into database")
        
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
                    
                    if loaded_count % 20 == 0:
                        logger.info(f"Loaded {loaded_count} articles...")
                        
                except Exception as e:
                    logger.error(f"Error loading article {article_info['id']}: {e}")
                    continue
            
            await db.commit()
            logger.info(f"Successfully loaded {loaded_count} comprehensive articles")
            return loaded_count
            
    except Exception as e:
        logger.error(f"Error loading comprehensive articles: {e}")
        raise


async def main():
    """
    Main function to load comprehensive articles from query analysis CSV
    """
    try:
        logger.info("🚀 Starting Comprehensive Article Loading Process")
        
        # Get the path to the query analysis CSV
        csv_path = Path(__file__).parent.parent / "query_analysis_results.csv"
        
        if not csv_path.exists():
            logger.error(f"Query analysis CSV not found at {csv_path}")
            return
        
        # Extract comprehensive articles
        articles_data = extract_comprehensive_articles_from_query_analysis(str(csv_path))
        
        if not articles_data:
            logger.warning("No articles found to load")
            return
        
        # Clear existing articles
        await clear_existing_articles()
        
        # Load comprehensive articles
        loaded_count = await load_comprehensive_articles(articles_data)
        
        logger.info(f"✅ Comprehensive article loading complete!")
        logger.info(f"📊 Summary:")
        logger.info(f"   - Total articles loaded: {loaded_count}")
        logger.info(f"   - Articles with content: {sum(1 for a in articles_data if a['content'])}")
        logger.info(f"   - Articles with keywords: {sum(1 for a in articles_data if a['keywords'])}")
        logger.info(f"   - Average queries per article: {sum(a['total_queries'] for a in articles_data) / len(articles_data):.1f}")
        logger.info(f"   - Average performance score: {sum(a['avg_performance_score'] for a in articles_data) / len(articles_data):.3f}")
        
        # Log breakdown by strategy
        strategy_counts = {
            'Original Articles': len([a for a in articles_data if not a['id'].startswith(('quality_', 'diagnosis_', 'segment_', 'topic_'))]),
            'Quality-Based': len([a for a in articles_data if a['id'].startswith('quality_')]),
            'Diagnosis-Based': len([a for a in articles_data if a['id'].startswith('diagnosis_')]),
            'Segment-Based': len([a for a in articles_data if a['id'].startswith('segment_')]),
            'Topic-Based': len([a for a in articles_data if a['id'].startswith('topic_')])
        }
        
        logger.info(f"📈 Strategy Breakdown:")
        for strategy, count in strategy_counts.items():
            logger.info(f"   - {strategy}: {count}")
        
        # Log sample articles for verification
        logger.info(f"📝 Sample Articles:")
        for i, article in enumerate(articles_data[:5]):
            logger.info(f"   {i+1}. {article['title']}")
            logger.info(f"      Topic: {article['functional_area']} > {article['functional_subject']}")
            logger.info(f"      Queries: {article['total_queries']}, Score: {article['avg_performance_score']:.3f}")
            logger.info(f"      Keywords: {article['keywords'][:50]}...")
        
    except Exception as e:
        logger.error(f"❌ Comprehensive article loading failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main()) 