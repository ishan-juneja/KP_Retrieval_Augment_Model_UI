"""
Pydantic schemas for API request/response validation
These schemas match the TypeScript types in the frontend
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum
import uuid


# ==================== Enum Classes ====================

class QueryQuality(str, Enum):
    GENERAL_CONVERSATION = "general_conversation"
    VAGUE_QUERY = "vague_query"
    UNSTRUCTURED_QUERY = "unstructured_query"
    WELL_STRUCTURED_QUERY = "well_structured_query"


class QueryDiagnosis(str, Enum):
    RESOLVED = "resolved"
    UNCLEAR_QUERY = "unclear_query"
    KB_MISSING = "kb_missing"
    BOTH_POSSIBLE = "both_possible"
    HALLUCINATION = "hallucination"
    UNCERTAIN = "uncertain"


class AnswerLabel(str, Enum):
    YES = "YES"
    PARTIAL = "PARTIAL"
    NO = "NO"


class BatchJobStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# ==================== Core Data Schemas ====================

class RetrievedSegment(BaseModel):
    """Schema for retrieved segments from Pinecone"""
    segment: str
    score: float
    article_id: Optional[str] = None
    chunk_index: Optional[int] = None


class QueryAnalysisResultBase(BaseModel):
    """Base schema for query analysis results"""
    query_id: str = Field(..., description="Unique identifier for the query")
    user_query: str = Field(..., description="The original user query")
    top_score: Optional[float] = Field(None, description="Highest retrieval score")
    avg_score: Optional[float] = Field(None, description="Average retrieval score")
    top_match_article_id: Optional[str] = Field(None, description="ID of top matching article")
    top_match_segment_type: Optional[str] = Field(None, description="Type of top matching segment")
    retrieved_segments: Optional[List[RetrievedSegment]] = Field(None, description="Retrieved segments")
    retrieved_article_ids: Optional[List[str]] = Field(None, description="List of retrieved article IDs")
    matched_score_threshold: Optional[bool] = Field(None, description="Whether score met threshold")
    answer_provided: Optional[bool] = Field(None, description="Whether an answer was provided")
    llm_answer: Optional[str] = Field(None, description="LLM-generated answer")
    query_quality: Optional[QueryQuality] = Field(None, description="Quality classification")
    query_diagnosis: Optional[QueryDiagnosis] = Field(None, description="Diagnosis of query issues")
    answer_score: Optional[float] = Field(None, description="Answer quality score")
    answer_label: Optional[AnswerLabel] = Field(None, description="Answer quality label")
    kb_recommendation: Optional[str] = Field(None, description="Knowledge base improvement recommendation")


class QueryAnalysisResult(QueryAnalysisResultBase):
    """Complete schema for query analysis results with metadata"""
    id: Optional[str] = Field(None, description="Database ID")
    session_id: Optional[str] = Field(None, description="Associated chat session ID")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class QueryAnalysisResultCreate(QueryAnalysisResultBase):
    """Schema for creating new query analysis results"""
    pass


# ==================== Chat Schemas ====================

class ChatMessageBase(BaseModel):
    """Base schema for chat messages"""
    role: str = Field(..., description="Message role (user/assistant)")
    content: str = Field(..., description="Message content")
    associated_article_id: Optional[str] = Field(None, description="Associated article ID")
    associated_article_title: Optional[str] = Field(None, description="Associated article title")
    retrieval_context: Optional[str] = Field(None, description="RAG retrieval context")
    context_score: Optional[float] = Field(None, description="Context relevance score")
    tokens_used: Optional[int] = Field(None, description="Tokens used for generation")


class ChatMessage(ChatMessageBase):
    """Complete schema for chat messages"""
    id: str = Field(..., description="Message ID")
    session_id: str = Field(..., description="Session ID")
    query_analysis_id: Optional[str] = Field(None, description="Associated query analysis ID")
    created_at: datetime = Field(..., description="Creation timestamp")


class ChatMessageCreate(ChatMessageBase):
    """Schema for creating new chat messages"""
    session_id: str = Field(..., description="Session ID")


class ChatSessionBase(BaseModel):
    """Base schema for chat sessions"""
    session_name: Optional[str] = Field(None, description="Session name")
    user_id: Optional[str] = Field(None, description="User ID")


class ChatSession(ChatSessionBase):
    """Complete schema for chat sessions"""
    id: str = Field(..., description="Session ID")
    message_count: int = Field(0, description="Number of messages")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class ChatSessionCreate(ChatSessionBase):
    """Schema for creating new chat sessions"""
    pass


# ==================== Request/Response Schemas ====================

class ChatRequest(BaseModel):
    """Schema for chat query requests"""
    query: str = Field(..., description="User query")
    session_id: Optional[str] = Field(None, description="Session ID (creates new if not provided)")
    chat_history: Optional[List[Dict[str, str]]] = Field(None, description="Previous chat history")
    top_k: Optional[int] = Field(5, description="Number of results to retrieve")
    namespace: Optional[str] = Field("knowledge-articles", description="Pinecone namespace")
    model: Optional[str] = Field("gpt-3.5-turbo", description="OpenAI model")

    @validator('top_k')
    def validate_top_k(cls, v):
        if v and (v < 1 or v > 50):
            raise ValueError('top_k must be between 1 and 50')
        return v


class ChatResponse(BaseModel):
    """Schema for chat query responses"""
    answer: str = Field(..., description="Generated answer")
    context: str = Field(..., description="Retrieved context")
    session_id: str = Field(..., description="Session ID")
    message_id: str = Field(..., description="Message ID")
    query_analysis: Optional[QueryAnalysisResult] = Field(None, description="Query analysis results")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")


# ==================== Analysis & Filtering Schemas ====================

class FilterParams(BaseModel):
    """Schema for filtering query analysis results"""
    diagnosis: Optional[List[QueryDiagnosis]] = Field(None, description="Filter by diagnosis")
    query_quality: Optional[List[QueryQuality]] = Field(None, description="Filter by query quality")
    answer_label: Optional[List[AnswerLabel]] = Field(None, description="Filter by answer label")
    article_ids: Optional[List[str]] = Field(None, description="Filter by article IDs")
    min_top_score: Optional[float] = Field(None, description="Minimum top score")
    max_top_score: Optional[float] = Field(None, description="Maximum top score")
    min_answer_score: Optional[float] = Field(None, description="Minimum answer score")
    max_answer_score: Optional[float] = Field(None, description="Maximum answer score")
    date_from: Optional[datetime] = Field(None, description="Start date filter")
    date_to: Optional[datetime] = Field(None, description="End date filter")
    search_query: Optional[str] = Field(None, description="Text search query")
    page: Optional[int] = Field(1, description="Page number")
    page_size: Optional[int] = Field(50, description="Page size")
    sort_by: Optional[str] = Field("created_at", description="Sort field")
    sort_order: Optional[str] = Field("desc", description="Sort order (asc/desc)")

    @validator('page')
    def validate_page(cls, v):
        if v and v < 1:
            raise ValueError('page must be greater than 0')
        return v

    @validator('page_size')
    def validate_page_size(cls, v):
        if v and (v < 1 or v > 1000):
            raise ValueError('page_size must be between 1 and 1000')
        return v


class PaginationInfo(BaseModel):
    """Schema for pagination information"""
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Page size")
    total_pages: int = Field(..., description="Total number of pages")
    total_items: int = Field(..., description="Total number of items")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_previous: bool = Field(..., description="Whether there is a previous page")


# ==================== Batch Processing Schemas ====================

class BatchUploadRequest(BaseModel):
    """Schema for batch file upload requests"""
    filename: str = Field(..., description="Original filename")
    file_content: str = Field(..., description="Base64 encoded CSV content")
    namespace: Optional[str] = Field("knowledge-articles", description="Pinecone namespace")
    top_k: Optional[int] = Field(5, description="Number of results per query")


class BatchJobBase(BaseModel):
    """Base schema for batch jobs"""
    filename: str = Field(..., description="Filename")
    user_id: Optional[str] = Field(None, description="User ID")


class BatchJob(BatchJobBase):
    """Complete schema for batch jobs"""
    id: str = Field(..., description="Job ID")
    status: BatchJobStatus = Field(..., description="Job status")
    total_queries: Optional[int] = Field(None, description="Total number of queries")
    processed_queries: int = Field(0, description="Number of processed queries")
    results_path: Optional[str] = Field(None, description="Path to results file")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Creation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    progress_percentage: Optional[float] = Field(None, description="Progress percentage")


class BatchSummary(BaseModel):
    """Schema for batch processing summary"""
    total_processed: int = Field(..., description="Total queries processed")
    avg_top_score: float = Field(..., description="Average top score")
    avg_answer_score: float = Field(..., description="Average answer score")
    resolved_count: int = Field(..., description="Number of resolved queries")
    resolved_percentage: float = Field(..., description="Percentage of resolved queries")
    high_score_count: int = Field(..., description="Number of high-scoring queries")
    low_score_count: int = Field(..., description="Number of low-scoring queries")
    diagnosis_distribution: Dict[str, int] = Field(..., description="Distribution by diagnosis")
    quality_distribution: Dict[str, int] = Field(..., description="Distribution by quality")


class BatchResults(BaseModel):
    """Schema for batch processing results"""
    job: BatchJob = Field(..., description="Job information")
    results: List[QueryAnalysisResult] = Field(..., description="Analysis results")
    summary: BatchSummary = Field(..., description="Summary statistics")


# ==================== Article Schemas ====================

class ArticleBase(BaseModel):
    """Base schema for articles"""
    id: str = Field(..., description="Article ID")
    title: Optional[str] = Field(None, description="Article title")
    keywords: Optional[str] = Field(None, description="Article keywords")
    functional_area: Optional[str] = Field(None, description="Functional area")
    functional_subject: Optional[str] = Field(None, description="Functional subject")


class Article(ArticleBase):
    """Complete schema for articles"""
    last_embedded_at: Optional[datetime] = Field(None, description="Last embedding timestamp")
    total_queries: int = Field(0, description="Total queries for this article")
    avg_performance_score: Optional[float] = Field(None, description="Average performance score")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class ArticleInsights(BaseModel):
    """Schema for article performance insights"""
    article: Article = Field(..., description="Article information")
    total_queries: int = Field(..., description="Total queries")
    avg_top_score: float = Field(..., description="Average top score")
    avg_answer_score: float = Field(..., description="Average answer score")
    resolved_percentage: float = Field(..., description="Resolution percentage")
    diagnosis_distribution: Dict[str, int] = Field(..., description="Diagnosis distribution")
    quality_distribution: Dict[str, int] = Field(..., description="Quality distribution")
    recent_queries: List[QueryAnalysisResult] = Field(..., description="Recent queries")
    recommendations: List[str] = Field(..., description="Improvement recommendations")


# ==================== API Response Schemas ====================

class APIResponse(BaseModel):
    """Generic API response schema"""
    success: bool = Field(..., description="Whether the request was successful")
    message: Optional[str] = Field(None, description="Response message")
    data: Optional[Any] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error message if unsuccessful")
    pagination: Optional[PaginationInfo] = Field(None, description="Pagination information")

    class Config:
        # Allow arbitrary types for the 'data' field
        arbitrary_types_allowed = True


class PaginatedResponse(BaseModel):
    """Schema for paginated responses"""
    items: List[Any] = Field(..., description="List of items")
    pagination: PaginationInfo = Field(..., description="Pagination information")
    
    class Config:
        arbitrary_types_allowed = True


# ==================== Error Schemas ====================

class ErrorDetail(BaseModel):
    """Schema for detailed error information"""
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    field: Optional[str] = Field(None, description="Field that caused the error")


class ValidationError(BaseModel):
    """Schema for validation errors"""
    errors: List[ErrorDetail] = Field(..., description="List of validation errors")


# ==================== Health Check Schema ====================

class HealthCheck(BaseModel):
    """Schema for health check responses"""
    status: str = Field(..., description="Health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    environment: str = Field(..., description="Environment")
    timestamp: datetime = Field(default_factory=datetime.now, description="Check timestamp")
    dependencies: Optional[Dict[str, str]] = Field(None, description="Dependency status") 