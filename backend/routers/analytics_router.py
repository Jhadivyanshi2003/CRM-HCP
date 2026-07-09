from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any
import json
from backend.database.db import get_db
from backend.services import interaction_service
from backend.langgraph.tools.summarize_interactions import summarize_interactions_tool
from backend.langgraph.tools.schedule_followup import schedule_followup_tool
from backend.langgraph.tools.retrieve_hcp_history import retrieve_hcp_history_tool

router = APIRouter(tags=["Analytics & Actions"])

class HCPRequest(BaseModel):
    hcp_name: str

class TextResponse(BaseModel):
    content: str

@router.post("/summary", response_model=TextResponse)
def summary_endpoint(payload: HCPRequest):
    """Generate a summary and chronological timeline of previous meetings for a specific doctor."""
    try:
        # We can run the summarize tool directly
        summary_result = summarize_interactions_tool.invoke({"hcp_name": payload.hcp_name})
        return TextResponse(content=summary_result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate summary: {str(e)}"
        )

@router.post("/followup", response_model=TextResponse)
def followup_endpoint(payload: HCPRequest):
    """Recommend follow-up tasks and reminders based on previous interactions with a doctor."""
    try:
        # Run the schedule follow up tool directly
        followup_result = schedule_followup_tool.invoke({"hcp_name": payload.hcp_name})
        return TextResponse(content=followup_result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to schedule follow-ups: {str(e)}"
        )

@router.get("/history/{hcp}", response_model=Dict[str, Any])
def history_endpoint(hcp: str):
    """Retrieve detailed interaction history, products/topics discussed, and sentiment trends for an HCP."""
    try:
        # Run retrieve history tool directly
        history_result_str = retrieve_hcp_history_tool.invoke({"hcp_name": hcp})
        try:
            return json.loads(history_result_str)
        except Exception:
            return {"raw_data": history_result_str}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve history: {str(e)}"
        )
