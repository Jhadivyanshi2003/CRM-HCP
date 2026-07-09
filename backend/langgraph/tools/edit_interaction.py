from langchain_core.tools import tool
import json
from typing import Dict, Any
from datetime import datetime
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interaction, update_interaction
from backend.schemas.interaction import HCPInteractionUpdate

@tool
def edit_interaction_tool(interaction_id: int, updates: Dict[str, Any]) -> str:
    """Edit fields in an existing interaction.
    Use this tool when the user asks to modify, correct, or update a specific interaction by its ID.
    """
    db = SessionLocal()
    try:
        db_obj = get_interaction(db, interaction_id)
        if not db_obj:
            return f"Interaction with ID {interaction_id} not found."
        
        # Convert date and time strings if present in the updates dictionary
        if "meeting_date" in updates and isinstance(updates["meeting_date"], str):
            try:
                updates["meeting_date"] = datetime.strptime(updates["meeting_date"], "%Y-%m-%d").date()
            except Exception:
                pass
        
        if "meeting_time" in updates and isinstance(updates["meeting_time"], str):
            try:
                time_str = updates["meeting_time"]
                parts = time_str.split(":")
                from datetime import time as dt_time
                updates["meeting_time"] = dt_time(int(parts[0]), int(parts[1]))
            except Exception:
                pass

        obj_in = HCPInteractionUpdate(**updates)
        updated_obj = update_interaction(db, db_obj, obj_in)
        
        return json.dumps({
            "status": "success",
            "message": f"Successfully updated interaction {interaction_id} for {updated_obj.hcp_name}.",
            "data": {
                "id": updated_obj.id,
                "hcp_name": updated_obj.hcp_name,
                "interaction_type": updated_obj.interaction_type,
                "meeting_date": str(updated_obj.meeting_date),
                "meeting_time": str(updated_obj.meeting_time),
                "topics_discussed": updated_obj.topics_discussed,
                "outcomes": updated_obj.outcomes,
                "follow_up_actions": updated_obj.follow_up_actions
            }
        })
    except Exception as e:
        return f"Error updating interaction: {str(e)}"
    finally:
        db.close()
