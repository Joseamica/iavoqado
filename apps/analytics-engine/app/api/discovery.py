"""Discovery API - File processing and business discovery"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import logging

from app.services.storage import download_file
from app.services.database import (
    get_data_source,
    get_data_sources_for_project,
    update_data_source_status,
    get_project,
    update_project_status,
)
from app.services.parsers.router import parse_file
from app.services.discovery.engine import run_discovery_for_project

router = APIRouter()
logger = logging.getLogger(__name__)


class ProcessRequest(BaseModel):
    project_id: str
    data_source_ids: list[str]


class BuildRequest(BaseModel):
    project_id: str


@router.post("/process")
async def process_files(request: ProcessRequest, background_tasks: BackgroundTasks):
    """Process uploaded files and run business discovery"""
    # Verify project exists
    project = get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Start processing in background
    background_tasks.add_task(
        _process_files_background,
        request.project_id,
        request.data_source_ids,
    )

    return {
        "status": "processing",
        "project_id": request.project_id,
        "files_queued": len(request.data_source_ids),
    }


async def _process_files_background(project_id: str, data_source_ids: list[str]):
    """Background task to process files"""
    logger.info(f"Starting file processing for project {project_id}")
    update_project_status(project_id, "processing")

    all_tables = []
    all_errors = []

    for ds_id in data_source_ids:
        try:
            # Get data source info
            data_source = get_data_source(ds_id)
            if not data_source:
                logger.error(f"Data source not found: {ds_id}")
                continue

            logger.info(f"Processing file: {data_source['original_filename']}")
            update_data_source_status(ds_id, "processing")

            # Download file from R2
            storage_path = data_source["storage_path"]
            file_content = download_file(storage_path)

            # Parse file
            result = parse_file(
                file_content,
                data_source["original_filename"],
                data_source["file_type"],
            )

            if result.success:
                # Extract table info for storing
                tables_info = [
                    {
                        "name": t.name,
                        "columns": t.columns,
                        "row_count": t.row_count,
                        "dtypes": t.dtypes,
                    }
                    for t in result.tables
                ]
                all_tables.extend(result.tables)

                update_data_source_status(
                    ds_id,
                    "processed",
                    tables_extracted=tables_info,
                    has_data_tables=len(result.tables) > 0,
                    has_context=result.text_content is not None,
                )

                logger.info(
                    f"Processed {data_source['original_filename']}: "
                    f"{len(result.tables)} tables, "
                    f"{len(result.text_content or '')} chars of text"
                )
            else:
                update_data_source_status(ds_id, "failed")
                all_errors.extend(result.errors)
                logger.error(f"Failed to parse {data_source['original_filename']}: {result.errors}")

        except Exception as e:
            logger.exception(f"Error processing data source {ds_id}")
            update_data_source_status(ds_id, "failed")
            all_errors.append(str(e))

    # Update project status
    if all_errors and not all_tables:
        update_project_status(project_id, "failed")
        logger.info(f"Failed processing for project {project_id}")
        return

    logger.info(f"Finished file processing for project {project_id}: {len(all_tables)} tables total")

    # Run discovery automatically after file processing
    try:
        logger.info(f"Running discovery for project {project_id}")
        discovery_result = await run_discovery_for_project(project_id)
        logger.info(f"Discovery completed for project {project_id}: {discovery_result.get('status')}")

        # Update project status based on discovery result
        # Always set to discovery_ready so chat is enabled
        # Questions can be answered later via onboarding flow
        if discovery_result.get("questions"):
            update_project_status(project_id, "discovery_ready")
        else:
            update_project_status(project_id, "ready")
    except Exception as e:
        logger.exception(f"Discovery failed for project {project_id}")
        update_project_status(project_id, "discovery_ready")


@router.get("/status/{project_id}")
async def get_discovery_status(project_id: str):
    """Get the status of business discovery for a project"""
    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    data_sources = get_data_sources_for_project(project_id)

    # Calculate progress
    total = len(data_sources)
    processed = sum(1 for ds in data_sources if ds["status"] in ("processed", "failed"))
    progress = (processed / total * 100) if total > 0 else 0

    # Collect all tables
    all_tables = []
    for ds in data_sources:
        if ds.get("tables_extracted"):
            import json
            tables = json.loads(ds["tables_extracted"]) if isinstance(ds["tables_extracted"], str) else ds["tables_extracted"]
            all_tables.extend(tables)

    return {
        "status": project["status"],
        "progress": progress,
        "project_id": project_id,
        "files_total": total,
        "files_processed": processed,
        "tables_found": len(all_tables),
        "tables": all_tables,
    }


@router.post("/build")
async def build_stores(request: BuildRequest, background_tasks: BackgroundTasks):
    """Build DuckDB and Vector DB stores after onboarding"""
    project = get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Start building in background
    background_tasks.add_task(_build_stores_background, request.project_id)

    return {
        "status": "building",
        "project_id": request.project_id,
    }


async def _build_stores_background(project_id: str):
    """Background task to build DuckDB and Vector stores"""
    # TODO: Implement in Phase 4
    # 1. Create DuckDB tables from parsed data
    # 2. Export to Parquet
    # 3. Upload Parquet to R2
    # 4. Create embeddings for context chunks
    # 5. Store embeddings in Turso Vector
    logger.info(f"Build stores not yet implemented for project {project_id}")
    pass


class RunDiscoveryRequest(BaseModel):
    project_id: str


@router.post("/run")
async def run_discovery(request: RunDiscoveryRequest):
    """Run discovery for a project (can be triggered manually)"""
    project = get_project(request.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        result = await run_discovery_for_project(request.project_id)
        return {
            "status": "completed",
            "project_id": request.project_id,
            "result": result,
        }
    except Exception as e:
        logger.exception(f"Discovery failed for project {request.project_id}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema/{project_id}")
async def get_schema(project_id: str):
    """Get the discovered schema for a project"""
    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    import json
    schema = project.get("schema_registry")
    if schema and isinstance(schema, str):
        schema = json.loads(schema)

    context = project.get("business_context")
    if context and isinstance(context, str):
        context = json.loads(context)

    return {
        "project_id": project_id,
        "vertical": context.get("vertical") if context else None,
        "vertical_confidence": context.get("vertical_confidence") if context else None,
        "schema": schema,
        "business_context": context,
    }


@router.get("/questions/{project_id}")
async def get_questions(project_id: str):
    """Get onboarding questions for a project"""
    from app.services.discovery.engine import DiscoveryEngine

    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    import json
    schema = project.get("schema_registry")
    if schema and isinstance(schema, str):
        schema = json.loads(schema)

    context = project.get("business_context")
    if context and isinstance(context, str):
        context = json.loads(context)

    if not schema:
        return {
            "project_id": project_id,
            "questions": [],
            "status": "no_schema",
        }

    # Generate questions based on current schema
    engine = DiscoveryEngine(project_id)
    questions = engine._generate_questions(
        schema,
        {
            "vertical": context.get("vertical") if context else "unknown",
            "confidence": context.get("vertical_confidence", 0.0) if context else 0.0,
        },
    )

    return {
        "project_id": project_id,
        "questions": questions,
        "status": project.get("status"),
    }
