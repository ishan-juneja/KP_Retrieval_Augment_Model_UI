"""
Batch processing API endpoints
Handles file uploads and batch query processing
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid
import base64
import os
import tempfile
import pandas as pd
from datetime import datetime
import logging
from sqlalchemy import select

from app.core.database import get_db, AsyncSessionLocal
from app.api.pipelines.rag_pipeline import get_rag_pipeline
from app.models.schemas import (
    BatchJob as BatchJobSchema,
    BatchUploadRequest,
    BatchResults,
    APIResponse
)
from app.models.database import BatchJob as BatchJobDB, QueryAnalysisResult

# Set up logging
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


@router.post("/upload", response_model=BatchJobSchema)
async def upload_batch_file(
    request: BatchUploadRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a CSV file for batch processing
    """
    try:
        # Decode base64 CSV content and save to temp file
        csv_bytes = base64.b64decode(request.file_content)
        temp_dir = tempfile.mkdtemp(prefix="batch_")
        csv_path = os.path.join(temp_dir, request.filename)
        with open(csv_path, "wb") as f:
            f.write(csv_bytes)

        # Read CSV to count queries
        df = pd.read_csv(csv_path)
        total_queries = len(df)

        # Create batch job record
        job_id = str(uuid.uuid4())
        job = BatchJobDB(
            id=job_id,
            filename=request.filename,
            original_filename=request.filename,
            file_size=len(csv_bytes),
            status="processing",
            total_queries=total_queries,
            processed_queries=0,
            started_at=datetime.utcnow()
        )
        db.add(job)
        await db.commit()

        # Launch background task
        background_tasks.add_task(run_batch_job, job_id, csv_path, request.namespace, request.top_k)

        return job
    except Exception as e:
        logger.error(f"Batch upload failed: {e}")
        raise HTTPException(status_code=500, detail="Batch upload failed")


async def run_batch_job(job_id: str, csv_path: str, namespace: str, top_k: int):
    """Background processing for batch job"""
    rag = get_rag_pipeline()
    async with AsyncSessionLocal() as db:
        try:
            results = await rag.run_batch_analysis(csv_path, namespace=namespace, top_k=top_k)

            # Insert each analysis result
            for r in results:
                analysis = QueryAnalysisResult(
                    **r,
                    id=uuid.uuid4(),
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                    session_id=None
                )
                db.add(analysis)

            # Update job status
            job = await db.get(BatchJobDB, job_id)
            if job:
                job.status = "completed"
                job.processed_queries = len(results)
                job.completed_at = datetime.utcnow()
                job.processing_time_seconds = (job.completed_at - job.started_at).total_seconds()

            await db.commit()
        except Exception as e:
            logger.error(f"Batch job {job_id} failed: {e}")
            job = await db.get(BatchJobDB, job_id)
            if job:
                job.status = "failed"
                job.error_message = str(e)
                await db.commit()


@router.get("/jobs", response_model=List[BatchJobSchema])
async def list_batch_jobs(
    db: AsyncSession = Depends(get_db)
):
    """
    List all batch processing jobs
    """
    result = await db.execute(
        select(BatchJobDB).order_by(BatchJobDB.created_at.desc())
    )
    return result.scalars().all()


@router.get("/jobs/{job_id}/status", response_model=BatchJobSchema)
async def get_batch_job_status(
    job_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get status of a specific batch job
    """
    job = await db.get(BatchJobDB, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job 