from langchain_core.tools import tool
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interactions
from backend.langgraph.llm import get_llm

@tool
def next_best_action_tool(hcp_name: str) -> str:
    """Recommend the next best sales/educational action for a doctor based on their history.
    Use this tool when the user asks for sales advice, strategy, or the 'Next Best Action' for a doctor.
    """
    db = SessionLocal()
    try:
        results = get_interactions(db, hcp_name=hcp_name)
        if not results:
            return f"No previous meeting history found for HCP '{hcp_name}'. Recommendation: Schedule a standard introductory visit to introduce our pharmaceutical product pipeline."
        
        # Sort by date descending and take up to 4 interactions
        recent_meetings = sorted(results, key=lambda x: (x.meeting_date, x.meeting_time), reverse=True)[:4]
        history_lines = []
        for r in recent_meetings:
            history_lines.append(
                f"- Date: {r.meeting_date}\n"
                f"  Topics: {r.topics_discussed}\n"
                f"  Sentiment: {r.observed_hcp_sentiment}\n"
                f"  Outcomes: {r.outcomes}\n"
                f"  Follow-up Actions: {r.follow_up_actions or 'None'}\n"
            )
            
        history_text = "\n".join(history_lines)
        
        prompt = f"""
        You are a senior medical representative strategy advisor. Analyze the meeting history below for Dr. {hcp_name}:
        
        Provide the 'Next Best Action' plan:
        1. Recommended Primary Action: Specific action (e.g. send clinical trial data, provide samples of drug X, schedule a lunch meeting).
        2. Relationship Positioning: How the rep should position the next conversation (leveraging their sentiment trends and topics discussed).
        3. Potential Objections & Responses: How to handle objections based on previous notes.
        
        Make your guidance professional, concise, and structured.
        
        Recent Meetings:
        {history_text}
        """
        
        llm = get_llm(temperature=0.3)
        res = llm.invoke(prompt)
        return res.content
    except Exception as e:
        return f"Error recommending next best action: {str(e)}"
    finally:
        db.close()
