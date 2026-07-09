from langchain_core.tools import tool
import json
from typing import Optional
from datetime import datetime
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interactions

@tool
def search_interactions_tool(
    query: Optional[str] = None,
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    meeting_date: Optional[str] = None
) -> str:
    """Search for interactions using filters like doctor's name, keyword, interaction type, or date.
    Use this tool when the user asks to look up, search, find, or list interactions based on criteria.
    """
    db = SessionLocal()
    try:
        m_date = None
        if meeting_date:
            try:
                m_date = datetime.strptime(meeting_date.strip(), "%Y-%m-%d").date()
            except Exception:
                pass
        
        results = get_interactions(
            db=db,
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            meeting_date=m_date,
            keyword=query
        )
        
        if not results:
            return "No interactions found matching the search criteria."
        
        data = []
        for r in results:
            data.append({
                "id": r.id,
                "hcp_name": r.hcp_name,
                "interaction_type": r.interaction_type,
                "meeting_date": str(r.meeting_date),
                "meeting_time": str(r.meeting_time),
                "topics_discussed": r.topics_discussed,
                "observed_hcp_sentiment": r.observed_hcp_sentiment,
                "outcomes": r.outcomes,
                "follow_up_actions": r.follow_up_actions
            })
            
        return json.dumps(data)
    except Exception as e:
        return f"Error executing search: {str(e)}"
    finally:
        db.close()
