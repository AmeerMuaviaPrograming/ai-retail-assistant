"""API routes for the AI Retail Assistant."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_llm_client
from app.db.session import get_db
from app.integrations.llm.llm_client import LLMClient
from app.schemas.ai import AIAssistantQuery, AIAssistantResponse
from app.services.ai_service import AIService

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


@router.post("/ask", response_model=AIAssistantResponse, dependencies=[Depends(get_current_user)])
def ask_assistant(
    payload: AIAssistantQuery,
    db: Session = Depends(get_db),
    llm_client: LLMClient = Depends(get_llm_client),
) -> AIAssistantResponse:
    service = AIService(db, llm_client)
    return service.ask(payload.question)
