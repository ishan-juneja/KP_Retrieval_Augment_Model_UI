"""
SQLAlchemy database models for KP RAG Dashboard
Matches the CSV schema structure and chat session requirements
"""

from sqlalchemy import Column, String, Float, Boolean, Integer, Text, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from datetime import datetime

from app.core.database import Base



class QueryAnalysisResult(Base):
    """
    Model for query analysis results
    Matches the existing CSV schema exactly:
    query_id,user_query,top_score,avg_score,top_match_article_id,top_match_segment_type,
    retrieved_segments,retrieved_article_ids,matched_score_threshold,answer_provided,
    llm_answer,query_quality,query_diagnosis,answer_score,answer_label,kb_recommendation
    """
    __tablename__ = "query_analysis_results"
    
    # Primary key (auto-generated UUID)
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Core query fields (exact CSV match)
    query_id = Column(String(255), unique=True, nullable=False, index=True)
    user_query = Column(Text, nullable=False)
    top_score = Column(Float, nullable=True)
    avg_score = Column(Float, nullable=True)
    top_match_article_id = Column(String(255), nullable=True, index=True)
    top_match_segment_type = Column(String(50), nullable=True)
    
    # JSON fields for complex data structures
    retrieved_segments = Column(JSONB, nullable=True)  # Array of segment objects
    retrieved_article_ids = Column(JSONB, nullable=True)  # Array of article IDs
    
    # Boolean flags
    matched_score_threshold = Column(Boolean, nullable=True)
    answer_provided = Column(Boolean, nullable=True)
    
    # Text responses and analysis
    llm_answer = Column(Text, nullable=True)
    query_quality = Column(String(50), nullable=True, index=True)  # enum-like field
    query_diagnosis = Column(String(50), nullable=True, index=True)  # enum-like field
    answer_score = Column(Float, nullable=True)
    answer_label = Column(String(20), nullable=True)  # YES/PARTIAL/NO
    kb_recommendation = Column(Text, nullable=True)
    
    # Metadata fields
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Optional session association
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=True)
    
    # Relationship to chat session
    session = relationship("ChatSession", back_populates="query_results")
    
    def __repr__(self):
        return f"<QueryAnalysisResult(query_id='{self.query_id}', diagnosis='{self.query_diagnosis}')>"


class ChatSession(Base):
    """
    Model for chat sessions
    Groups related messages and query analysis results
    """
    __tablename__ = "chat_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    session_name = Column(String(255), nullable=True)
    user_id = Column(String(255), nullable=True, index=True)  # For future user management
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Computed field for message count (can be updated via trigger or application logic)
    message_count = Column(Integer, default=0)
    
    # Relationships
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    query_results = relationship("QueryAnalysisResult", back_populates="session")
    
    def __repr__(self):
        return f"<ChatSession(id='{self.id}', name='{self.session_name}')>"


class ChatMessage(Base):
    """
    Model for individual chat messages
    Stores both user queries and assistant responses with RAG metadata
    """
    __tablename__ = "chat_messages"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    session_id = Column(UUID(as_uuid=True), ForeignKey("chat_sessions.id"), nullable=False, index=True)
    
    # Message content
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    
    # Article association (for assistant responses)
    associated_article_id = Column(String(255), nullable=True, index=True)
    associated_article_title = Column(Text, nullable=True)
    
    # RAG metadata (for assistant responses)
    retrieval_context = Column(Text, nullable=True)  # Full context used for generation
    context_score = Column(Float, nullable=True)  # Top retrieval score
    tokens_used = Column(Integer, nullable=True)  # Token count for cost tracking
    
    # Reference to query analysis (if this message triggered analysis)
    query_analysis_id = Column(UUID(as_uuid=True), ForeignKey("query_analysis_results.id"), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    query_analysis = relationship("QueryAnalysisResult")
    
    def __repr__(self):
        return f"<ChatMessage(role='{self.role}', session_id='{self.session_id}')>"


class Article(Base):
    """
    Model for article metadata
    Synced from the Knowledge Handling articles data
    """
    __tablename__ = "articles"
    
    id = Column(String(255), primary_key=True)  # Article ID from knowledge base
    title = Column(Text, nullable=True)
    content = Column(Text, nullable=True)  # Generated content from queries and answers
    keywords = Column(Text, nullable=True)
    functional_area = Column(String(255), nullable=True, index=True)  # Primary topic
    functional_subject = Column(String(255), nullable=True, index=True)  # Subtopic
    
    # Performance metrics (computed/aggregated from query analysis)
    total_queries = Column(Integer, default=0)
    avg_performance_score = Column(Float, nullable=True)  # Average top_score
    avg_answer_score = Column(Float, nullable=True)  # Average answer_score
    resolution_rate = Column(Float, nullable=True)  # Percentage of resolved queries
    
    # Query analysis metadata (JSON fields for complex data)
    query_qualities = Column(JSONB, nullable=True)  # Array of query quality labels
    query_diagnoses = Column(JSONB, nullable=True)  # Array of query diagnosis labels
    answer_labels = Column(JSONB, nullable=True)  # Array of answer labels (YES/PARTIAL/NO)
    sample_queries = Column(JSONB, nullable=True)  # Array of sample queries
    
    # Embedding metadata
    last_embedded_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    metrics = relationship("ArticleMetrics", back_populates="article")
    
    def __repr__(self):
        return f"<Article(id='{self.id}', title='{self.title}', area='{self.functional_area}')>"


class ArticleMetrics(Base):
    """
    Model for daily article performance metrics
    Aggregated data for analytics dashboard
    """
    __tablename__ = "article_metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(String(255), ForeignKey("articles.id"), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    
    # Daily metrics
    query_count = Column(Integer, default=0)
    avg_top_score = Column(Float, nullable=True)
    avg_answer_score = Column(Float, nullable=True)
    resolved_count = Column(Integer, default=0)
    resolution_rate = Column(Float, nullable=True)  # resolved_count / query_count
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    article = relationship("Article", back_populates="metrics")
    
    # Unique constraint on article_id + date
    __table_args__ = (
        {"schema": None}  # Default schema
    )
    
    def __repr__(self):
        return f"<ArticleMetrics(article_id='{self.article_id}', date='{self.date}')>"


class BatchJob(Base):
    """
    Model for batch processing jobs
    Tracks file uploads and processing status
    """
    __tablename__ = "batch_jobs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(String(255), nullable=True, index=True)
    
    # File information
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=True)
    file_size = Column(Integer, nullable=True)
    
    # Processing status
    status = Column(String(50), nullable=False, default="pending", index=True)  # enum-like
    total_queries = Column(Integer, nullable=True)
    processed_queries = Column(Integer, default=0)
    
    # Results
    results_path = Column(String(255), nullable=True)  # Path to results file
    error_message = Column(Text, nullable=True)
    
    # Processing metadata
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    processing_time_seconds = Column(Float, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage"""
        if not self.total_queries or self.total_queries == 0:
            return 0.0
        return (self.processed_queries / self.total_queries) * 100
    
    def __repr__(self):
        return f"<BatchJob(id='{self.id}', status='{self.status}', filename='{self.filename}')>"


class DiagnosticTestCase(Base):
    """
    Model for article diagnostic test cases
    Used for testing article performance with generated queries
    """
    __tablename__ = "diagnostic_test_cases"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(String(255), ForeignKey("articles.id"), nullable=False, index=True)
    
    # Test case details
    test_query = Column(Text, nullable=False)
    expected_outcome = Column(String(50), nullable=True)  # Expected diagnosis
    description = Column(Text, nullable=True)
    is_edge_case = Column(Boolean, default=False)
    
    # Test categorization
    test_category = Column(String(100), nullable=True)  # e.g., "positive_case", "negative_case", "edge_case"
    difficulty_level = Column(String(20), nullable=True)  # e.g., "easy", "medium", "hard"
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)  # User who created the test case
    
    # Relationships
    article = relationship("Article")
    
    def __repr__(self):
        return f"<DiagnosticTestCase(id='{self.id}', article_id='{self.article_id}')>"


class DiagnosticTestRun(Base):
    """
    Model for diagnostic test run results
    Groups multiple test cases and their results
    """
    __tablename__ = "diagnostic_test_runs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    article_id = Column(String(255), ForeignKey("articles.id"), nullable=False, index=True)
    
    # Run metadata
    run_name = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False, default="pending")  # pending, running, completed, failed
    
    # Test summary (computed after run completion)
    total_tests = Column(Integer, default=0)
    passed_tests = Column(Integer, default=0)
    failed_tests = Column(Integer, default=0)
    pass_rate = Column(Float, nullable=True)
    avg_performance_score = Column(Float, nullable=True)
    
    # Run timing
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_by = Column(String(255), nullable=True)
    
    # Relationships
    article = relationship("Article")
    
    def __repr__(self):
        return f"<DiagnosticTestRun(id='{self.id}', article_id='{self.article_id}', status='{self.status}')>"


# Create indexes for common queries
from sqlalchemy import Index

# Index for query analysis filtering
Index('idx_query_analysis_diagnosis_quality', QueryAnalysisResult.query_diagnosis, QueryAnalysisResult.query_quality)
Index('idx_query_analysis_scores', QueryAnalysisResult.top_score, QueryAnalysisResult.answer_score)
Index('idx_query_analysis_created_at', QueryAnalysisResult.created_at)

# Index for chat message ordering
Index('idx_chat_messages_session_created', ChatMessage.session_id, ChatMessage.created_at)

# Index for article metrics aggregation
Index('idx_article_metrics_date_article', ArticleMetrics.date, ArticleMetrics.article_id) 

