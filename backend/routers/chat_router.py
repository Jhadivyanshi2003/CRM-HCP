from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import logging
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from backend.langgraph.graph import graph

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

class ChatMessage(BaseModel):
    sender: str  # "user" or "assistant"
    text: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []

class ChatResponse(BaseModel):
    response: str
    tool_called: Optional[str] = None
    tool_output: Optional[Dict[str, Any]] = None

@router.post("", response_model=ChatResponse)
def chat_endpoint(payload: ChatRequest):
    """Process a conversational input from the representative using the LangGraph StateGraph agent."""
    messages = []
    
    # Reconstruct conversation history for LangGraph
    for h in payload.history:
        if h.sender == "user":
            messages.append(HumanMessage(content=h.text))
        else:
            messages.append(AIMessage(content=h.text))
            
    # Add new message
    messages.append(HumanMessage(content=payload.message))
    
    try:
        # Execute the compiled graph
        result = graph.invoke({"messages": messages})
        
        last_messages = result.get("messages", [])
        if not last_messages:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="The LangGraph agent did not return any messages."
            )
            
        final_response = ""
        tool_called = None
        tool_output_data = None
        
        # Walk backward to find the final response text and any tools executed
        for m in reversed(last_messages):
            if isinstance(m, AIMessage) and m.content and not final_response:
                final_response = m.content
            if isinstance(m, ToolMessage):
                if not tool_called:
                    tool_called = m.name
                if not tool_output_data:
                    try:
                        tool_output_data = json.loads(m.content)
                    except Exception:
                        tool_output_data = {"raw_text": m.content}
                        
        # Fallback if final_response is still empty
        if not final_response:
            for m in reversed(last_messages):
                if isinstance(m, AIMessage):
                    final_response = m.content
                    break
                    
        return ChatResponse(
            response=final_response or "Task executed successfully.",
            tool_called=tool_called,
            tool_output=tool_output_data
        )
    except Exception as e:
        logger.error(f"LangGraph execution error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution failed: {str(e)}"
        )
