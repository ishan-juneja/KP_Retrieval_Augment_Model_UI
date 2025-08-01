"""
RAG Pipeline - Wrapper for existing embedPinecone.py functionality
Provides async interface and error handling for the existing RAG system
"""

import sys
import os
import asyncio
from typing import List, Dict, Any, Tuple, Optional
import pandas as pd
from datetime import datetime
import logging

# Absolute path to the Knowledge Handling directory
# We need to go *four* levels up from this file:
# pipelines/ -> api/ -> app/ -> backend/ -> project root,
# then into KP_RAG/Knowledge Handling.

# Path to KP_RAG/Knowledge_Handling (no space)
knowledge_handling_path = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '../../../../KP_RAG/Knowledge_Handling')
)
# Ensure the path exists before adding it to sys.path (helps with debugging)
if os.path.isdir(knowledge_handling_path):
    sys.path.append(knowledge_handling_path)
else:
    # We cannot reference logger before it is created, so fall back to print.
    print(f"⚠️ Knowledge handling path does not exist: {knowledge_handling_path}")

# Set up logging
logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    Pipeline wrapper for existing RAG functionality
    Provides async interface over the existing embedPinecone.py functions
    """
    
    def __init__(self):
        self._rag_module = None
        self._initialized = False
    
    async def _ensure_initialized(self):
        """
        Lazy initialization of the RAG module
        Only imports when actually needed to avoid startup errors
        """
        if not self._initialized:
            try:
                # Import the existing RAG functions
                # After appending the Knowledge Handling directory to sys.path, the
                # module can be imported directly by name. Importing via the
                # *variable* name `knowledge_handling_path` does **not** work – it is
                # a string holding the path, not a valid Python package. Import the
                # module itself instead.

                from embedPinecone import (
                    rag_chat, 
                    search_index, 
                    run_query_analysis,
                    embed_single_article,
                    classify_query_quality,
                    diagnose_query,
                    evaluate_answer_quality,
                    generate_kb_recommendation,
                    generate_test_prompts_from_article
                )
                
                self._rag_chat = rag_chat
                self._search_index = search_index
                self._run_query_analysis = run_query_analysis
                self._embed_single_article = embed_single_article
                self._classify_query_quality = classify_query_quality
                self._diagnose_query = diagnose_query
                self._evaluate_answer_quality = evaluate_answer_quality
                self._generate_kb_recommendation = generate_kb_recommendation
                self._generate_test_prompts_from_article = generate_test_prompts_from_article
                
                self._initialized = True
                logger.info("✅ RAG pipeline initialized successfully")
                
            except ImportError as e:
                logger.error(f"❌ Failed to import RAG functions: {e}")
                self._initialized = False
                raise
            except Exception as e:
                logger.error(f"❌ Unexpected error initializing RAG pipeline: {e}")
                self._initialized = False
                raise
    
    async def test_connectivity(self) -> Dict[str, Any]:
        """
        Test RAG pipeline connectivity and return status
        """
        try:
            await self._ensure_initialized()
            
            # Try a simple test query to verify everything works
            test_result = await self.search_knowledge_base(
                query="test connectivity",
                top_k=1,
                namespace="knowledge-articles"
            )
            
            return {
                'success': True,
                'message': 'RAG pipeline connectivity verified',
                'test_results_count': len(test_result.get('matches', []))
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'RAG pipeline connectivity failed: {str(e)}',
                'error': str(e)
            }
    
    async def process_single_query(
        self,
        query: str,
        chat_history: List[Dict[str, str]] = None,
        top_k: int = 5,
        namespace: str = "knowledge-articles",
        model: str = "gpt-3.5-turbo"
    ) -> Tuple[str, str]:
        """
        Process a single query using the existing rag_chat function
        
        Args:
            query: User query string
            chat_history: List of previous messages
            top_k: Number of results to retrieve
            namespace: Pinecone namespace
            model: OpenAI model to use
            
        Returns:
            Tuple of (answer, context)
        """
        await self._ensure_initialized()
        
        try:
            # Convert chat_history to the format expected by rag_chat
            formatted_history = []
            if chat_history:
                for msg in chat_history:
                    formatted_history.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })
            
            # Call the existing rag_chat function
            # Note: This function is synchronous, but we're in an async context
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._rag_chat(
                    query=query,
                    chat_history=formatted_history,
                    top_k=top_k,
                    namespace=namespace,
                    model=model
                )
            )
            
            # rag_chat now returns (answer, context, matches)
            return result
            
        except Exception as e:
            logger.error(f"Error in process_single_query: {e}")
            return (
                f"I apologize, but I encountered an error processing your query: {str(e)}", 
                ""
            )
    
    async def search_knowledge_base(
        self,
        query: str,
        top_k: int = 5,
        namespace: str = "knowledge-articles"
    ) -> Dict[str, Any]:
        """
        Search the knowledge base using the existing search_index function
        
        Args:
            query: Search query
            top_k: Number of results to retrieve
            namespace: Pinecone namespace
            
        Returns:
            Dictionary with search results
        """
        await self._ensure_initialized()
        
        try:
            # Call the existing search_index function
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self._search_index(
                    query=query,
                    top_k=top_k,
                    namespace=namespace
                )
            )
            
            # search_index prints results but doesn't return them
            # We need to modify this to return structured data
            # For now, return a placeholder structure
            return {
                'query': query,
                'matches': [],  # This would need to be populated from actual results
                'namespace': namespace,
                'top_k': top_k
            }
            
        except Exception as e:
            logger.error(f"Error in search_knowledge_base: {e}")
            return {
                'query': query,
                'matches': [],
                'error': str(e)
            }
    
    async def run_batch_analysis(
        self,
        csv_file_path: str,
        namespace: str = "knowledge-articles",
        top_k: int = 5,
        relevance_threshold: float = 0.75
    ) -> List[Dict[str, Any]]:
        """
        Run batch analysis using the existing run_query_analysis function
        
        Args:
            csv_file_path: Path to CSV file with queries
            namespace: Pinecone namespace
            top_k: Number of results per query
            relevance_threshold: Score threshold for relevance
            
        Returns:
            List of analysis results
        """
        await self._ensure_initialized()
        
        try:
            # Call the existing run_query_analysis function
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                lambda: self._run_query_analysis(
                    query_list_path=csv_file_path,
                    namespace=namespace,
                    top_k=top_k,
                    relevance_threshold=relevance_threshold
                )
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Error in run_batch_analysis: {e}")
            raise
    
    async def re_embed_article(
        self,
        article_row: pd.Series,
        namespace: str = "knowledge-articles"
    ) -> Dict[str, Any]:
        """
        Re-embed a single article using the existing embed_single_article function
        
        Args:
            article_row: Pandas Series with article data
            namespace: Pinecone namespace
            
        Returns:
            Dictionary with re-embedding results
        """
        await self._ensure_initialized()
        
        try:
            start_time = datetime.now()
            
            # Call the existing embed_single_article function
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self._embed_single_article(
                    article_row=article_row,
                    namespace=namespace
                )
            )
            
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()
            
            return {
                'success': True,
                'article_id': str(article_row.get('Id', 'unknown')),
                'processing_time_seconds': processing_time,
                'timestamp': end_time.isoformat(),
                'namespace': namespace
            }
            
        except Exception as e:
            logger.error(f"Error in re_embed_article: {e}")
            return {
                'success': False,
                'error': str(e),
                'article_id': str(article_row.get('Id', 'unknown'))
            }
    
    async def analyze_query_quality(
        self,
        query: str
    ) -> str:
        """
        Classify query quality using the existing classify_query_quality function
        
        Args:
            query: User query to analyze
            
        Returns:
            Quality classification string
        """
        await self._ensure_initialized()
        
        try:
            loop = asyncio.get_event_loop()
            quality = await loop.run_in_executor(
                None,
                lambda: self._classify_query_quality(query)
            )
            
            return quality
            
        except Exception as e:
            logger.error(f"Error in analyze_query_quality: {e}")
            return "uncertain"
    
    async def diagnose_query_issues(
        self,
        query: str,
        top_score: float,
        avg_score: float,
        answer_score: float,
        retrieved_segments: List[Dict],
        query_quality: str
    ) -> str:
        """
        Diagnose query issues using the existing diagnose_query function
        
        Args:
            query: User query
            top_score: Top retrieval score
            avg_score: Average retrieval score
            answer_score: Answer quality score
            retrieved_segments: List of retrieved segments
            query_quality: Quality classification
            
        Returns:
            Diagnosis string
        """
        await self._ensure_initialized()
        
        try:
            loop = asyncio.get_event_loop()
            diagnosis = await loop.run_in_executor(
                None,
                lambda: self._diagnose_query(
                    query=query,
                    top_score=top_score,
                    avg_score=avg_score,
                    answer_score=answer_score,
                    retrieved_segments=retrieved_segments,
                    query_quality=query_quality
                )
            )
            
            return diagnosis
            
        except Exception as e:
            logger.error(f"Error in diagnose_query_issues: {e}")
            return "uncertain"
    
    async def evaluate_answer_quality(
        self,
        query: str,
        context: str,
        answer: str,
        model: str = "gpt-3.5-turbo"
    ) -> Tuple[float, str]:
        """
        Evaluate answer quality using the existing evaluate_answer_quality function
        
        Args:
            query: Original query
            context: Retrieved context
            answer: Generated answer
            model: Model used for evaluation
            
        Returns:
            Tuple of (score, label)
        """
        await self._ensure_initialized()
        
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._evaluate_answer_quality(
                    query=query,
                    context=context,
                    answer=answer,
                    model=model
                )
            )
            
            # Parse the result string (format: "score,label")
            try:
                score_str, label = result.split(',')
                score = float(score_str)
                return score, label.strip()
            except (ValueError, AttributeError):
                return 0.0, "NO"
            
        except Exception as e:
            logger.error(f"Error in evaluate_answer_quality: {e}")
            return 0.0, "NO"
    
    async def generate_knowledge_base_recommendation(
        self,
        query: str,
        answer: str,
        top_match_metadata: Dict,
        namespace: str = "knowledge-articles",
        model: str = "gpt-3.5-turbo"
    ) -> str:
        """
        Generate KB recommendation using the existing generate_kb_recommendation function
        
        Args:
            query: User query
            answer: Generated answer
            top_match_metadata: Metadata from top match
            namespace: Pinecone namespace
            model: Model for recommendation generation
            
        Returns:
            Recommendation string
        """
        await self._ensure_initialized()
        
        try:
            loop = asyncio.get_event_loop()
            recommendation = await loop.run_in_executor(
                None,
                lambda: self._generate_kb_recommendation(
                    query=query,
                    answer=answer,
                    top_match_metadata=top_match_metadata,
                    namespace=namespace,
                    model=model
                )
            )
            
            return recommendation
            
        except Exception as e:
            logger.error(f"Error in generate_knowledge_base_recommendation: {e}")
            return f"Unable to generate recommendation: {str(e)}"

    async def generate_test_queries_for_article(
        self,
        article_text: str,
        model: str = "gpt-3.5-turbo"
    ) -> list[str]:
        """
        Generate realistic user queries for a given article body using the helper in embedPinecone.
        """
        await self._ensure_initialized()
        loop = asyncio.get_event_loop()
        queries = await loop.run_in_executor(
            None,
            lambda: self._generate_test_prompts_from_article(article_text, model)
        )
        return queries


# Create global pipeline instance
rag_pipeline = RAGPipeline()


def get_rag_pipeline() -> RAGPipeline:
    """
    Get the RAG pipeline instance
    Used for dependency injection in FastAPI
    """
    return rag_pipeline 