from langchain_core.tools import tool
from pydantic import BaseModel, Field
from datetime import date, time, datetime
from typing import Optional
import json
import logging
from backend.database.db import SessionLocal
from backend.services.interaction_service import create_interaction
from backend.schemas.interaction import HCPInteractionCreate
from backend.langgraph.llm import get_llm

logger = logging.getLogger(__name__)

class ExtractedInteraction(BaseModel):
    hcp_name: str = Field(description="Name of the healthcare professional/doctor")
    interaction_type: str = Field(description="Type of interaction: In-Person, Video Call, Email, Phone, or Meeting")
    meeting_date: str = Field(description="Date of meeting in YYYY-MM-DD format. If not mentioned or relative, default to current date.")
    meeting_time: str = Field(description="Time of meeting in HH:MM format. If not mentioned, default to '09:00'.")
    attendees: Optional[str] = Field(None, description="Attendees other than the doctor and representative")
    topics_discussed: str = Field(description="Topics discussed (products, therapeutics, etc.)")
    materials_shared: Optional[str] = Field(None, description="Brochures, clinical literature shared")
    samples_distributed: Optional[str] = Field(None, description="Samples of drugs given")
    observed_hcp_sentiment: str = Field(description="Observed sentiment: Positive, Neutral, or Negative")
    outcomes: str = Field(description="Meeting outcome")
    follow_up_actions: Optional[str] = Field(None, description="Action items for the representative")
    voice_notes: Optional[str] = Field(None, description="Extra notes")

@tool
def log_interaction_tool(raw_text: str) -> str:
    """Log an interaction from a natural language note. Extracts fields, validates, and saves.
    Use this tool when the user inputs a conversational note describing a doctor meeting.
    """
    current_date_str = datetime.now().strftime("%Y-%m-%d")
    prompt = f"""
    Today is {current_date_str}. Parse the following notes and extract all details.
    
    Notes:
    {raw_text}
    """
    
    extracted = None
    try:
        llm = get_llm()
        structured_llm = llm.with_structured_output(ExtractedInteraction)
        extracted = structured_llm.invoke(prompt)
    except Exception as e:
        logger.error(f"Error in tool-based structured output: {e}. Trying fallback JSON extraction.")
        # Fallback using standard prompt
        fallback_prompt = f"""
        Extract the interaction fields from the medical rep's notes as a JSON object.
        Today's date is: {current_date_str}.
        
        The JSON object must have keys:
        - hcp_name (string)
        - interaction_type (string, e.g. In-Person, Video Call, Email, Phone)
        - meeting_date (string, YYYY-MM-DD)
        - meeting_time (string, HH:MM)
        - attendees (string or null)
        - topics_discussed (string)
        - materials_shared (string or null)
        - samples_distributed (string or null)
        - observed_hcp_sentiment (string, one of: Positive, Neutral, Negative)
        - outcomes (string)
        - follow_up_actions (string or null)
        - voice_notes (string or null)
        
        Return ONLY valid JSON block.
        
        Notes:
        {raw_text}
        """
        try:
            llm_fallback = get_llm(temperature=0.0)
            res = llm_fallback.invoke(fallback_prompt)
            # Find the JSON block
            content = res.content.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            data = json.loads(content)
            extracted = ExtractedInteraction(**data)
        except Exception as fallback_err:
            return f"Failed to parse or extract interaction from raw text. Error: {str(fallback_err)}"

    if not extracted:
        return "Failed to extract interaction from text."

    # Parse and insert to Database
    db = SessionLocal()
    try:
        # Date coercion
        try:
            m_date = datetime.strptime(extracted.meeting_date, "%Y-%m-%d").date()
        except Exception:
            m_date = date.today()
            
        # Time coercion
        try:
            time_str = extracted.meeting_time or "09:00"
            parts = time_str.split(":")
            m_time = time(int(parts[0]), int(parts[1]))
        except Exception:
            m_time = time(9, 0)
            
        interaction_in = HCPInteractionCreate(
            hcp_name=extracted.hcp_name,
            interaction_type=extracted.interaction_type,
            meeting_date=m_date,
            meeting_time=m_time,
            attendees=extracted.attendees,
            topics_discussed=extracted.topics_discussed,
            materials_shared=extracted.materials_shared,
            samples_distributed=extracted.samples_distributed,
            observed_hcp_sentiment=extracted.observed_hcp_sentiment,
            outcomes=extracted.outcomes,
            follow_up_actions=extracted.follow_up_actions,
            voice_notes=extracted.voice_notes
        )
        
        db_obj = create_interaction(db, interaction_in)
        return json.dumps({
            "status": "success",
            "message": f"Successfully logged interaction with {db_obj.hcp_name}.",
            "data": {
                "id": db_obj.id,
                "hcp_name": db_obj.hcp_name,
                "interaction_type": db_obj.interaction_type,
                "meeting_date": str(db_obj.meeting_date),
                "meeting_time": str(db_obj.meeting_time),
                "topics_discussed": db_obj.topics_discussed,
                "observed_hcp_sentiment": db_obj.observed_hcp_sentiment,
                "outcomes": db_obj.outcomes,
                "follow_up_actions": db_obj.follow_up_actions
            }
        })
    except Exception as e:
        logger.error(f"Error saving to db: {e}")
        return f"Error saving interaction to database: {str(e)}"
    finally:
        db.close()
