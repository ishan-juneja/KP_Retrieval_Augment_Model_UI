"""
Chat API endpoints for real-time RAG queries
Handles single queries, session management, and query analysis
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime
import uuid
import time
import logging
from typing import List, Optional

from app.core.database import get_db
from app.api.pipelines.rag_pipeline import get_rag_pipeline, RAGPipeline
from app.models.database import (
    ChatSession as DBChatSession,
    ChatMessage as DBChatMessage,
    QueryAnalysisResult as DBQueryAnalysisResult
)
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    ChatSession,
    ChatMessage,
    ChatSessionCreate,
    QueryAnalysisResult,
    APIResponse
)

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


async def create_or_get_session(
    session_id: Optional[str],
    db: AsyncSession,
    session_name: Optional[str] = None
) -> DBChatSession:
    """
    Create a new session or get existing one
    
    Args:
        session_id: Existing session ID or None to create new
        db: Database session
        session_name: Name for new session
        
    Returns:
        Database chat session object
    """
    if session_id:
        # Get existing session
        result = await db.execute(
            select(DBChatSession).where(DBChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
        
        return session
    else:
        # Create new session
        new_session = DBChatSession(
            id=uuid.uuid4(),
            session_name=session_name or f"Chat Session {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            user_id=None  # TODO: Add user management later
        )
        
        db.add(new_session)
        await db.flush()  # Get the ID without committing
        
        return new_session


async def save_query_analysis_background(
    query_analysis_data: dict,
    db_session_factory
):
    """
    Background task to save comprehensive query analysis
    This runs after the response is sent to the user
    """
    try:
        async with db_session_factory() as db:
            # Create the full query analysis record
            analysis_record = DBQueryAnalysisResult(**query_analysis_data)
            db.add(analysis_record)
            await db.commit()
            
            logger.info(f"Saved query analysis for query_id: {query_analysis_data['query_id']}")
            
    except Exception as e:
        logger.error(f"Failed to save query analysis: {e}")


@router.post("/query", response_model=ChatResponse)
async def process_chat_query(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    rag_pipeline: RAGPipeline = Depends(get_rag_pipeline)
):
    """
    Process a single chat query with full RAG analysis
    
    This endpoint:
    1. Processes the query through the RAG pipeline
    2. Saves the chat message to the session
    3. Runs comprehensive analysis in the background
    4. Returns the response immediately for better UX
    """
    start_time = time.time()
    
    try:
        # Create or get chat session
        session = await create_or_get_session(
            session_id=request.session_id,
            db=db,
            session_name=None
        )
        
        # Process query through RAG pipeline
        answer, context, matches = await rag_pipeline.process_single_query(
            query=request.query,
            chat_history=request.chat_history,
            top_k=request.top_k,
            namespace=request.namespace,
            model=request.model
        )

        # Derive top score if matches present
        top_score_val = matches[0]["score"] if matches else None
        
        # Create user message
        user_message = DBChatMessage(
            id=uuid.uuid4(),
            session_id=session.id,
            role="user",
            content=request.query
        )
        
        # Create assistant message
        assistant_message = DBChatMessage(
            id=uuid.uuid4(),
            session_id=session.id,
            role="assistant",
            content=answer,
            retrieval_context=context[:10000] if context else None,  # Truncate long context
            context_score=top_score_val,
            tokens_used=None     # Will be populated by background analysis
        )
        
        # Save messages to database
        db.add(user_message)
        db.add(assistant_message)
        
        # Update session message count
        session.message_count = (session.message_count or 0) + 2
        session.updated_at = func.now()
        
        await db.commit()
        
        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Schedule comprehensive analysis as background task
        # This includes quality analysis, diagnosis, scoring, etc.
        background_tasks.add_task(
            run_comprehensive_analysis,
            query=request.query,
            answer=answer,
            context=context,
            session_id=str(session.id),
            message_id=str(assistant_message.id),
            namespace=request.namespace,
            top_k=request.top_k,
            matches=matches
        )
        
        # Return immediate response
        return ChatResponse(
            answer=answer,
            context=context,
            session_id=str(session.id),
            message_id=str(assistant_message.id),
            query_analysis=None,  # Will be available later via separate endpoint
            processing_time_ms=processing_time_ms
        )
        
    except Exception as e:
        logger.error(f"Error processing chat query: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")


async def run_comprehensive_analysis(
    query: str,
    answer: str,
    context: str,
    session_id: str,
    message_id: str,
    namespace: str,
    top_k: int,
    matches: list
):
    """
    Run comprehensive query analysis in the background
    This includes quality classification, diagnosis, scoring, and recommendations
    """
    try:
        # Import here to avoid circular imports
        from app.core.database import AsyncSessionLocal
        
        rag_pipeline = get_rag_pipeline()
        
        # Generate unique query ID
        query_id = f"chat_{message_id}"
        
        # Run quality analysis
        query_quality = await rag_pipeline.analyze_query_quality(query)
        
        # Evaluate answer quality
        answer_score, answer_label = await rag_pipeline.evaluate_answer_quality(
            query=query,
            context=context,
            answer=answer
        )
        
        # Extract retrieval info from matches returned by Pinecone
        top_score = matches[0]['score'] if matches else 0.0
        avg_score = (sum(m['score'] for m in matches) / len(matches)) if matches else 0.0

        retrieved_segments = [
            {
                'segment': m['metadata'].get('segment', ''),
                'score': m['score'],
                'article_id': m['metadata'].get('article_id'),
                'chunk_index': m['metadata'].get('chunk_index')
            }
            for m in matches
        ]

        retrieved_article_ids = list({m['metadata'].get('article_id') for m in matches}) if matches else []

        top_match_metadata = matches[0]['metadata'] if matches else {}
        
        # Diagnose query issues
        diagnosis = await rag_pipeline.diagnose_query_issues(
            query=query,
            top_score=top_score,
            avg_score=avg_score,
            answer_score=answer_score,
            retrieved_segments=retrieved_segments,
            query_quality=query_quality
        )
        
        # Generate knowledge base recommendation
        kb_recommendation = await rag_pipeline.generate_knowledge_base_recommendation(
            query=query,
            answer=answer,
            top_match_metadata=top_match_metadata,
            namespace=namespace
        )
        
        # Save comprehensive analysis to database
        async with AsyncSessionLocal() as db:
            # Create query analysis record
            analysis_record = DBQueryAnalysisResult(
                id=uuid.uuid4(),
                query_id=query_id,
                user_query=query,
                top_score=top_score,
                avg_score=avg_score,
                top_match_article_id=top_match_metadata.get('article_id') if matches else None,
                top_match_segment_type=top_match_metadata.get('segment') if matches else None,
                retrieved_segments=retrieved_segments,
                retrieved_article_ids=retrieved_article_ids,
                matched_score_threshold=top_score > 0.75 if matches else None,
                answer_provided=len(answer) > 10,
                llm_answer=answer,
                query_quality=query_quality,
                query_diagnosis=diagnosis,
                answer_score=answer_score,
                answer_label=answer_label,
                kb_recommendation=kb_recommendation,
                session_id=session_id
            )
            
            db.add(analysis_record)
            
            # Update assistant message with analysis ID
            message_result = await db.execute(
                select(DBChatMessage).where(DBChatMessage.id == message_id)
            )
            message = message_result.scalar_one_or_none()
            
            if message:
                message.query_analysis_id = analysis_record.id
                message.context_score = top_score
                # TODO: Calculate actual token usage
                message.tokens_used = len(query.split()) + len(answer.split())
            
            await db.commit()
            
        logger.info(f"Completed comprehensive analysis for query_id: {query_id}")
        
    except Exception as e:
        logger.error(f"Failed to run comprehensive analysis: {e}")


@router.get("/sessions", response_model=List[ChatSession])
async def list_chat_sessions(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    List chat sessions with pagination
    """
    try:
        result = await db.execute(
            select(DBChatSession)
            .order_by(DBChatSession.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        
        sessions = result.scalars().all()
        
        return [
            ChatSession(
                id=str(session.id),
                session_name=session.session_name,
                user_id=session.user_id,
                message_count=session.message_count or 0,
                created_at=session.created_at,
                updated_at=session.updated_at
            )
            for session in sessions
        ]
        
    except Exception as e:
        logger.error(f"Error listing chat sessions: {e}")
        raise HTTPException(status_code=500, detail="Failed to list sessions")


# ---- NEW ENDPOINT: Get single session ----

@router.get("/sessions/{session_id}", response_model=ChatSession)
async def get_chat_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Return metadata for a single chat session."""
    try:
        result = await db.execute(
            select(DBChatSession).where(DBChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return ChatSession(
            id=str(session.id),
            session_name=session.session_name,
            user_id=session.user_id,
            message_count=session.message_count or 0,
            created_at=session.created_at,
            updated_at=session.updated_at
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching session {session_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch session")


@router.post("/sessions", response_model=ChatSession)
async def create_chat_session(
    request: ChatSessionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new chat session
    """
    try:
        new_session = DBChatSession(
            id=uuid.uuid4(),
            session_name=request.session_name or f"Chat Session {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            user_id=request.user_id
        )
        
        db.add(new_session)
        await db.commit()
        await db.refresh(new_session)
        
        return ChatSession(
            id=str(new_session.id),
            session_name=new_session.session_name,
            user_id=new_session.user_id,
            message_count=0,
            created_at=new_session.created_at,
            updated_at=new_session.updated_at
        )
        
    except Exception as e:
        logger.error(f"Error creating chat session: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessage])
async def get_session_messages(
    session_id: str,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    Get messages for a specific chat session
    """
    try:
        result = await db.execute(
            select(DBChatMessage)
            .where(DBChatMessage.session_id == session_id)
            .order_by(DBChatMessage.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        
        messages = result.scalars().all()
        
        return [
            ChatMessage(
                id=str(message.id),
                session_id=str(message.session_id),
                role=message.role,
                content=message.content,
                associated_article_id=message.associated_article_id,
                associated_article_title=message.associated_article_title,
                retrieval_context=message.retrieval_context,
                context_score=message.context_score,
                tokens_used=message.tokens_used,
                query_analysis_id=str(message.query_analysis_id) if message.query_analysis_id else None,
                created_at=message.created_at
            )
            for message in messages
        ]
        
    except Exception as e:
        logger.error(f"Error getting session messages: {e}")
        raise HTTPException(status_code=500, detail="Failed to get messages")


@router.delete("/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a chat session and all its messages
    """
    try:
        result = await db.execute(
            select(DBChatSession).where(DBChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        await db.delete(session)
        await db.commit()
        
        return {"success": True, "message": "Session deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting chat session: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete session")


@router.get("/sessions/{session_id}/analysis", response_model=List[QueryAnalysisResult])
async def get_session_analysis(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get query analysis results for a specific session
    """
    try:
        result = await db.execute(
            select(DBQueryAnalysisResult)
            .where(DBQueryAnalysisResult.session_id == session_id)
            .order_by(DBQueryAnalysisResult.created_at.desc())
        )
        
        analyses = result.scalars().all()
        
        return [
            QueryAnalysisResult(
                id=str(analysis.id),
                query_id=analysis.query_id,
                user_query=analysis.user_query,
                top_score=analysis.top_score,
                avg_score=analysis.avg_score,
                top_match_article_id=analysis.top_match_article_id,
                top_match_segment_type=analysis.top_match_segment_type,
                retrieved_segments=analysis.retrieved_segments or [],
                retrieved_article_ids=analysis.retrieved_article_ids or [],
                matched_score_threshold=analysis.matched_score_threshold,
                answer_provided=analysis.answer_provided,
                llm_answer=analysis.llm_answer,
                query_quality=analysis.query_quality,
                query_diagnosis=analysis.query_diagnosis,
                answer_score=analysis.answer_score,
                answer_label=analysis.answer_label,
                kb_recommendation=analysis.kb_recommendation,
                session_id=str(analysis.session_id) if analysis.session_id else None,
                created_at=analysis.created_at,
                updated_at=analysis.updated_at
            )
            for analysis in analyses
        ]
        
    except Exception as e:
        logger.error(f"Error getting session analysis: {e}")
        raise HTTPException(status_code=500, detail="Failed to get analysis") 