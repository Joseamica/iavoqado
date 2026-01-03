"""Query API - AI Agent query processing"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Any

from app.services.agent.core import process_query as agent_process_query

router = APIRouter()
logger = logging.getLogger(__name__)


class QueryRequest(BaseModel):
    project_id: str
    question: str
    conversation_id: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    question_type: Optional[str] = None
    agent_plan: Optional[dict] = None
    execution_steps: Optional[list] = None
    generated_sql: Optional[str] = None
    result: Optional[Any] = None
    sources: Optional[list] = None
    model_used: Optional[str] = None
    tokens_input: Optional[int] = None
    tokens_output: Optional[int] = None


@router.post("", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query through the AI Agent"""
    logger.info(f"Processing query for project {request.project_id}: {request.question[:100]}")

    try:
        result = await agent_process_query(
            project_id=request.project_id,
            question=request.question,
            conversation_id=request.conversation_id,
        )

        return QueryResponse(
            answer=result.get("answer", "No pude procesar tu pregunta."),
            question_type=result.get("question_type"),
            generated_sql=result.get("generated_sql"),
            result=result.get("result"),
            model_used=result.get("model_used"),
        )

    except Exception as e:
        logger.exception(f"Query processing error: {e}")
        return QueryResponse(
            answer=f"Error procesando tu pregunta: {str(e)}",
            question_type="error",
        )
