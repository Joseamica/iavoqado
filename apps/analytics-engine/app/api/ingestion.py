"""Ingestion API - Endpoints for incremental upload processing"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal, Optional
import json
import logging

from app.services.ingestion.incremental import IncrementalIngestion
from app.services.storage import download_file
from app.services.database import DatabaseService

router = APIRouter()
logger = logging.getLogger(__name__)


class ProcessIncrementalRequest(BaseModel):
    """Request to process a file for incremental ingestion"""
    project_id: str
    data_source_id: str
    storage_path: str
    filename: str
    file_type: str


class ConfirmActionRequest(BaseModel):
    """Request to confirm user's action choice"""
    project_id: str
    data_source_id: str
    action: Literal['append', 'replace', 'new_table']
    target_table: Optional[str] = None


class IncrementalResponse(BaseModel):
    """Response from incremental processing"""
    status: str
    action: Optional[str] = None
    table: Optional[str] = None
    rows_affected: int = 0
    message: str
    options: Optional[list] = None


@router.post("/process-incremental", response_model=IncrementalResponse)
async def process_incremental(request: ProcessIncrementalRequest):
    """
    Process a file for incremental ingestion.

    Computes file hash, analyzes structure, finds matching tables,
    and returns recommendation (auto-process or needs confirmation).
    """
    try:
        logger.info(f"Processing incremental upload: {request.filename} for project {request.project_id}")

        # Download file from R2
        file_content = download_file(request.storage_path)

        if not file_content:
            raise HTTPException(status_code=404, detail="File not found in storage")

        # Process with incremental service
        ingestion = IncrementalIngestion(request.project_id)
        result = await ingestion.process_file(
            file_content,
            request.filename,
            request.file_type,
        )

        # Build update values
        updates = []
        params = []

        if result.file_hash:
            updates.append("file_hash = ?")
            params.append(result.file_hash)

        if result.file_size:
            updates.append("file_size = ?")
            params.append(result.file_size)

        if result.structure_hash:
            updates.append("structure_hash = ?")
            params.append(result.structure_hash)

        if result.date_range_start:
            updates.append("date_range_start = ?")
            params.append(result.date_range_start)

        if result.date_range_end:
            updates.append("date_range_end = ?")
            params.append(result.date_range_end)

        # Phase 1B: Save text content, metadata, and tables info
        if result.text_content:
            updates.append("text_content = ?")
            params.append(result.text_content[:50000] if len(result.text_content) > 50000 else result.text_content)

        if result.metadata:
            updates.append("metadata = ?")
            params.append(json.dumps(result.metadata))

        if result.tables_extracted:
            updates.append("tables_extracted = ?")
            params.append(json.dumps(result.tables_extracted))

        # Set status based on result
        if result.status == 'skipped':
            updates.append("status = ?")
            params.append("skipped")
            updates.append("action_taken = ?")
            params.append("SKIP")
        elif result.status == 'needs_confirmation':
            updates.append("status = ?")
            params.append("pending_confirmation")
            updates.append("needs_confirmation = ?")
            params.append(1)
            if result.options:
                updates.append("confirmation_options = ?")
                params.append(json.dumps(result.options))
        elif result.status == 'processed':
            updates.append("status = ?")
            params.append("processed")
            if result.action:
                updates.append("action_taken = ?")
                params.append(result.action.upper())
            if result.table:
                updates.append("target_table = ?")
                params.append(result.table)
        else:  # error
            updates.append("status = ?")
            params.append("failed")

        # Execute update
        if updates:
            params.append(request.data_source_id)
            sql = f"UPDATE data_sources SET {', '.join(updates)} WHERE id = ?"
            DatabaseService.execute_write(sql, tuple(params))

        logger.info(f"Incremental processing complete: status={result.status}, action={result.action}")

        return IncrementalResponse(
            status=result.status,
            action=result.action,
            table=result.table,
            rows_affected=result.rows_affected,
            message=result.message or "",
            options=result.options,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Error processing incremental upload: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/confirm-action", response_model=IncrementalResponse)
async def confirm_action(request: ConfirmActionRequest):
    """
    Confirm user's choice for ambiguous uploads.

    Called after user selects an action from the options
    presented when status was 'needs_confirmation'.
    """
    try:
        logger.info(f"Confirming action: {request.action} for {request.data_source_id}")

        ingestion = IncrementalIngestion(request.project_id)
        result = await ingestion.confirm_action(
            request.data_source_id,
            request.action,
            request.target_table,
        )

        return IncrementalResponse(
            status=result.status,
            action=result.action,
            table=result.table,
            rows_affected=result.rows_affected,
            message=result.message or "",
        )

    except Exception as e:
        logger.exception(f"Error confirming action: {e}")
        raise HTTPException(status_code=500, detail=str(e))
