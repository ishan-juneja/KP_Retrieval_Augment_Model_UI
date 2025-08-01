"""
Test suite for RAG Pipeline functionality
Tests the wrapper around the existing embedPinecone.py functions
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import pandas as pd
from datetime import datetime

from app.api.pipelines.rag_pipeline import RAGPipeline


class TestRAGPipeline:
    """Test cases for RAGPipeline class"""
    
    @pytest.fixture
    def rag_pipeline(self):
        """Create a fresh RAG pipeline instance for each test"""
        return RAGPipeline()
    
    @pytest.fixture
    def mock_rag_functions(self):
        """Mock the RAG functions from embedPinecone"""
        with patch('app.api.pipelines.rag_pipeline.rag_chat') as mock_rag_chat, \
             patch('app.api.pipelines.rag_pipeline.search_index') as mock_search, \
             patch('app.api.pipelines.rag_pipeline.run_query_analysis') as mock_analysis, \
             patch('app.api.pipelines.rag_pipeline.embed_single_article') as mock_embed, \
             patch('app.api.pipelines.rag_pipeline.classify_query_quality') as mock_classify, \
             patch('app.api.pipelines.rag_pipeline.diagnose_query') as mock_diagnose, \
             patch('app.api.pipelines.rag_pipeline.evaluate_answer_quality') as mock_evaluate, \
             patch('app.api.pipelines.rag_pipeline.generate_kb_recommendation') as mock_recommend, \
             patch('app.api.pipelines.rag_pipeline.generate_test_prompts_from_article') as mock_generate:
            
            # Set up return values
            mock_rag_chat.return_value = {
                'answer': 'Test answer',
                'context': 'Test context',
                'matches': [{'score': 0.85, 'metadata': {'text': 'Test match'}}]
            }
            
            mock_search.return_value = {
                'matches': [
                    {'score': 0.85, 'metadata': {'text': 'Test match 1'}},
                    {'score': 0.75, 'metadata': {'text': 'Test match 2'}}
                ]
            }
            
            mock_analysis.return_value = [
                {
                    'query_id': 'test_001',
                    'user_query': 'Test query',
                    'top_score': 0.85,
                    'avg_score': 0.80,
                    'query_quality': 'well_structured_query',
                    'query_diagnosis': 'resolved'
                }
            ]
            
            mock_embed.return_value = {
                'success': True,
                'message': 'Article embedded successfully',
                'article_id': 'test_article_001'
            }
            
            mock_classify.return_value = 'well_structured_query'
            mock_diagnose.return_value = 'resolved'
            mock_evaluate.return_value = (0.85, 'high_quality')
            mock_recommend.return_value = 'Add more specific examples to improve clarity'
            mock_generate.return_value = [
                'What is the main policy?',
                'How do I apply for this?',
                'What are the requirements?'
            ]
            
            yield {
                'rag_chat': mock_rag_chat,
                'search_index': mock_search,
                'run_query_analysis': mock_analysis,
                'embed_single_article': mock_embed,
                'classify_query_quality': mock_classify,
                'diagnose_query': mock_diagnose,
                'evaluate_answer_quality': mock_evaluate,
                'generate_kb_recommendation': mock_recommend,
                'generate_test_prompts_from_article': mock_generate
            }
    
    @pytest.mark.asyncio
    async def test_initialization(self, rag_pipeline, mock_rag_functions):
        """Test that the pipeline initializes correctly"""
        await rag_pipeline._ensure_initialized()
        
        assert rag_pipeline._initialized is True
        assert hasattr(rag_pipeline, '_rag_chat')
        assert hasattr(rag_pipeline, '_search_index')
        assert hasattr(rag_pipeline, '_run_query_analysis')
    
    @pytest.mark.asyncio
    async def test_connectivity_test_success(self, rag_pipeline, mock_rag_functions):
        """Test connectivity test when everything works"""
        result = await rag_pipeline.test_connectivity()
        
        assert result['success'] is True
        assert 'message' in result
        assert 'test_results_count' in result
    
    @pytest.mark.asyncio
    async def test_connectivity_test_failure(self, rag_pipeline):
        """Test connectivity test when initialization fails"""
        # Don't mock the functions to simulate import failure
        result = await rag_pipeline.test_connectivity()
        
        assert result['success'] is False
        assert 'message' in result
    
    @pytest.mark.asyncio
    async def test_process_single_query(self, rag_pipeline, mock_rag_functions):
        """Test processing a single query"""
        query = "What is the vacation policy?"
        chat_history = [{"role": "user", "content": "Previous question"}]
        
        answer, context = await rag_pipeline.process_single_query(
            query=query,
            chat_history=chat_history,
            top_k=5,
            namespace="knowledge-articles",
            model="gpt-3.5-turbo"
        )
        
        assert answer == "Test answer"
        assert context == "Test context"
        
        # Verify the mock was called correctly
        mock_rag_functions['rag_chat'].assert_called_once()
        call_args = mock_rag_functions['rag_chat'].call_args
        assert call_args[1]['query'] == query
        assert call_args[1]['chat_history'] == chat_history
        assert call_args[1]['top_k'] == 5
        assert call_args[1]['namespace'] == "knowledge-articles"
        assert call_args[1]['model'] == "gpt-3.5-turbo"
    
    @pytest.mark.asyncio
    async def test_search_knowledge_base(self, rag_pipeline, mock_rag_functions):
        """Test searching the knowledge base"""
        query = "vacation policy"
        
        result = await rag_pipeline.search_knowledge_base(
            query=query,
            top_k=3,
            namespace="knowledge-articles"
        )
        
        assert 'matches' in result
        assert len(result['matches']) == 2
        assert result['matches'][0]['score'] == 0.85
        
        # Verify the mock was called correctly
        mock_rag_functions['search_index'].assert_called_once()
        call_args = mock_rag_functions['search_index'].call_args
        assert call_args[1]['query'] == query
        assert call_args[1]['top_k'] == 3
        assert call_args[1]['namespace'] == "knowledge-articles"
    
    @pytest.mark.asyncio
    async def test_run_batch_analysis(self, rag_pipeline, mock_rag_functions):
        """Test running batch analysis on CSV file"""
        csv_path = "test_queries.csv"
        
        result = await rag_pipeline.run_batch_analysis(
            csv_file_path=csv_path,
            namespace="knowledge-articles",
            top_k=5,
            relevance_threshold=0.75
        )
        
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]['query_id'] == 'test_001'
        assert result[0]['user_query'] == 'Test query'
        
        # Verify the mock was called correctly
        mock_rag_functions['run_query_analysis'].assert_called_once()
        call_args = mock_rag_functions['run_query_analysis'].call_args
        assert call_args[1]['query_list_path'] == csv_path
        assert call_args[1]['namespace'] == "knowledge-articles"
        assert call_args[1]['top_k'] == 5
        assert call_args[1]['relevance_threshold'] == 0.75
    
    @pytest.mark.asyncio
    async def test_re_embed_article(self, rag_pipeline, mock_rag_functions):
        """Test re-embedding a single article"""
        article_row = pd.Series({
            'Id': 'test_article_001',
            'Title': 'Test Article',
            'HRHD_CCS_HRHD_Keywords__c': 'test, keywords',
            'HRHD_CCS_HRHD_HR_Functional_Area__c': 'HR',
            'HRHD_CCS_HRHD_HR_Sub_Function__c': 'Policies',
            'CleanedArticleBody': 'This is the article content'
        })
        
        result = await rag_pipeline.re_embed_article(
            article_row=article_row,
            namespace="knowledge-articles"
        )
        
        assert result['success'] is True
        assert result['article_id'] == 'test_article_001'
        
        # Verify the mock was called correctly
        mock_rag_functions['embed_single_article'].assert_called_once()
        call_args = mock_rag_functions['embed_single_article'].call_args
        assert call_args[1]['article_row'].equals(article_row)
        assert call_args[1]['namespace'] == "knowledge-articles"
    
    @pytest.mark.asyncio
    async def test_analyze_query_quality(self, rag_pipeline, mock_rag_functions):
        """Test analyzing query quality"""
        query = "What is the vacation policy?"
        
        quality = await rag_pipeline.analyze_query_quality(query)
        
        assert quality == 'well_structured_query'
        
        # Verify the mock was called correctly
        mock_rag_functions['classify_query_quality'].assert_called_once_with(query)
    
    @pytest.mark.asyncio
    async def test_diagnose_query_issues(self, rag_pipeline, mock_rag_functions):
        """Test diagnosing query issues"""
        query = "What is the vacation policy?"
        top_score = 0.85
        avg_score = 0.80
        answer_score = 0.82
        retrieved_segments = [{'text': 'Test segment', 'score': 0.85}]
        query_quality = 'well_structured_query'
        
        diagnosis = await rag_pipeline.diagnose_query_issues(
            query=query,
            top_score=top_score,
            avg_score=avg_score,
            answer_score=answer_score,
            retrieved_segments=retrieved_segments,
            query_quality=query_quality
        )
        
        assert diagnosis == 'resolved'
        
        # Verify the mock was called correctly
        mock_rag_functions['diagnose_query'].assert_called_once()
        call_args = mock_rag_functions['diagnose_query'].call_args
        assert call_args[1]['query'] == query
        assert call_args[1]['top_score'] == top_score
        assert call_args[1]['avg_score'] == avg_score
        assert call_args[1]['answer_score'] == answer_score
        assert call_args[1]['retrieved_segments'] == retrieved_segments
        assert call_args[1]['query_quality'] == query_quality
    
    @pytest.mark.asyncio
    async def test_evaluate_answer_quality(self, rag_pipeline, mock_rag_functions):
        """Test evaluating answer quality"""
        query = "What is the vacation policy?"
        context = "The vacation policy allows 20 days per year"
        answer = "Employees get 20 vacation days annually"
        
        score, label = await rag_pipeline.evaluate_answer_quality(
            query=query,
            context=context,
            answer=answer,
            model="gpt-3.5-turbo"
        )
        
        assert score == 0.85
        assert label == 'high_quality'
        
        # Verify the mock was called correctly
        mock_rag_functions['evaluate_answer_quality'].assert_called_once()
        call_args = mock_rag_functions['evaluate_answer_quality'].call_args
        assert call_args[1]['query'] == query
        assert call_args[1]['context'] == context
        assert call_args[1]['answer'] == answer
        assert call_args[1]['model'] == "gpt-3.5-turbo"
    
    @pytest.mark.asyncio
    async def test_generate_knowledge_base_recommendation(self, rag_pipeline, mock_rag_functions):
        """Test generating knowledge base recommendations"""
        query = "What is the vacation policy?"
        answer = "Employees get 20 vacation days annually"
        top_match_metadata = {
            'article_id': 'test_article_001',
            'text': 'The vacation policy allows 20 days per year'
        }
        
        recommendation = await rag_pipeline.generate_knowledge_base_recommendation(
            query=query,
            answer=answer,
            top_match_metadata=top_match_metadata,
            namespace="knowledge-articles",
            model="gpt-3.5-turbo"
        )
        
        assert recommendation == 'Add more specific examples to improve clarity'
        
        # Verify the mock was called correctly
        mock_rag_functions['generate_kb_recommendation'].assert_called_once()
        call_args = mock_rag_functions['generate_kb_recommendation'].call_args
        assert call_args[1]['query'] == query
        assert call_args[1]['answer'] == answer
        assert call_args[1]['top_match_metadata'] == top_match_metadata
        assert call_args[1]['namespace'] == "knowledge-articles"
        assert call_args[1]['model'] == "gpt-3.5-turbo"
    
    @pytest.mark.asyncio
    async def test_generate_test_queries_for_article(self, rag_pipeline, mock_rag_functions):
        """Test generating test queries for an article"""
        article_text = "This article explains the vacation policy for employees"
        
        queries = await rag_pipeline.generate_test_queries_for_article(
            article_text=article_text,
            model="gpt-3.5-turbo"
        )
        
        assert isinstance(queries, list)
        assert len(queries) == 3
        assert queries[0] == 'What is the main policy?'
        assert queries[1] == 'How do I apply for this?'
        assert queries[2] == 'What are the requirements?'
        
        # Verify the mock was called correctly
        mock_rag_functions['generate_test_prompts_from_article'].assert_called_once()
        call_args = mock_rag_functions['generate_test_prompts_from_article'].call_args
        assert call_args[1]['article_text'] == article_text
        assert call_args[1]['model'] == "gpt-3.5-turbo"
    
    @pytest.mark.asyncio
    async def test_error_handling_in_process_single_query(self, rag_pipeline, mock_rag_functions):
        """Test error handling in process_single_query"""
        # Make the mock raise an exception
        mock_rag_functions['rag_chat'].side_effect = Exception("RAG system error")
        
        with pytest.raises(Exception, match="RAG system error"):
            await rag_pipeline.process_single_query("Test query")
    
    @pytest.mark.asyncio
    async def test_error_handling_in_search_knowledge_base(self, rag_pipeline, mock_rag_functions):
        """Test error handling in search_knowledge_base"""
        # Make the mock raise an exception
        mock_rag_functions['search_index'].side_effect = Exception("Search error")
        
        with pytest.raises(Exception, match="Search error"):
            await rag_pipeline.search_knowledge_base("Test query")
    
    @pytest.mark.asyncio
    async def test_lazy_initialization(self, rag_pipeline):
        """Test that functions are only initialized when first called"""
        # Should not be initialized yet
        assert rag_pipeline._initialized is False
        
        # Try to call a method without initialization
        with pytest.raises(Exception):
            await rag_pipeline.process_single_query("Test query")


class TestRAGPipelineIntegration:
    """Integration tests for RAG Pipeline with real dependencies"""
    
    @pytest.mark.asyncio
    async def test_pipeline_with_real_imports(self):
        """Test that the pipeline can import real RAG functions"""
        # This test will only pass if the RAG system is properly set up
        try:
            pipeline = RAGPipeline()
            result = await pipeline.test_connectivity()
            
            # If we get here, the imports worked
            assert isinstance(result, dict)
            assert 'success' in result
            
        except ImportError:
            # This is expected if the RAG system isn't set up
            pytest.skip("RAG system not available for integration testing")
    
    @pytest.mark.asyncio
    async def test_pipeline_initialization_with_missing_dependencies(self):
        """Test pipeline behavior when RAG dependencies are missing"""
        # Mock the import to fail
        with patch('builtins.__import__', side_effect=ImportError("No module named 'embedPinecone'")):
            pipeline = RAGPipeline()
            
            with pytest.raises(ImportError):
                await pipeline._ensure_initialized()


if __name__ == "__main__":
    pytest.main([__file__]) 