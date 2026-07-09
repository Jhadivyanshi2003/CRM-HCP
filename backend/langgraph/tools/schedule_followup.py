from langchain_core.tools import tool
from datetime import datetime
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interactions
from backend.langgraph.llm import get_llm

@tool
def schedule_followup_tool(hcp_name: str) -> str:
    """Recommend follow-up tasks and generate reminders for a doctor based on their interaction history.
    Use this tool when the user asks to schedule a follow-up, recommend tasks, or set reminders for an HCP.
    """
    db = SessionLocal()
    try:
        results = get_interactions(db, hcp_name=hcp_name)
        if not results:
            return f"No previous meetings found for HCP '{hcp_name}'. We recommend establishing initial contact."
        
        # Take the 3 most recent interactions
        recent_meetings = results[:3]
        history_lines = []
        for r in recent_meetings:
            history_lines.append(
                f"- Date: {r.meeting_date}\n"
                f"  Outcomes: {r.outcomes}\n"
                f"  Follow-up Actions: {r.follow_up_actions or 'None'}\n"
            )
            
        history_text = "\n".join(history_lines)
        current_date_str = datetime.now().strftime("%Y-%m-%d")
        
        prompt = f"""
        You are a CRM scheduler. Recommend follow-up actions and reminders for Dr. {hcp_name}.
        Today's date is: {current_date_str}.
        
        Review the recent meeting history below and outline:
        1. Recommended next tasks (e.g. sending a specific medical paper, scheduling a follow-up call, distributing new samples).
        2. Target dates (relative to today, including specific dates).
        3. Reminder notification templates for the representative.
        
        Recent Meetings:
        {history_text}
        """
        
        llm = get_llm(temperature=0.3)
        res = llm.invoke(prompt)
        return res.content
    except Exception as e:
        return f"Error scheduling follow-ups: {str(e)}"
    finally:
        db.close()
