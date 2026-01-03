"""Onboarding API - Handle onboarding questions"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class GenerateQuestionsRequest(BaseModel):
    project_id: str


@router.post("/generate")
async def generate_questions(request: GenerateQuestionsRequest):
    """Generate onboarding questions based on discovered data"""
    # TODO: Implement in Phase 3
    # This will be called after discovery to generate questions like:
    # - "Is 'Emp' column the employee ID?"
    # - "Are these two products the same?"
    # - "Did you already upload this file?"
    return {
        "status": "generating",
        "project_id": request.project_id,
    }


@router.get("/questions/{project_id}")
async def get_questions(project_id: str):
    """Get pending onboarding questions for a project"""
    # TODO: Will query from Turso
    return {
        "project_id": project_id,
        "questions": [],
    }
