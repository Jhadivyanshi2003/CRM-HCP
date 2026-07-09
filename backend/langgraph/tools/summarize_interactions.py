from langchain_core.tools import tool
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interactions
from backend.langgraph.llm import get_llm

@tool
def summarize_interactions_tool(hcp_name: str) -> str:
    """Summarize all previous meetings with a specific doctor and generate a concise chronological timeline.
    Use this tool when the user asks for a summary of meetings, a timeline, or an overall review of interactions with a doctor.
    """
    db = SessionLocal()
    try:
        results = get_interactions(db, hcp_name=hcp_name)
        if not results:
            return f"No previous meetings found for HCP '{hcp_name}'."
        
        # Sort by date ascending for a proper chronological timeline
        results_asc = sorted(results, key=lambda x: (x.meeting_date, x.meeting_time))
        
        history_lines = []
        for i, r in enumerate(results_asc, 1):
            history_lines.append(
                f"[{r.meeting_date} at {r.meeting_time}] Interaction: {r.interaction_type}\n"
                f"- Topics: {r.topics_discussed}\n"
                f"- Materials/Samples: Shared {r.materials_shared or 'None'}, Distributed {r.samples_distributed or 'None'}\n"
                f"- Sentiment: {r.observed_hcp_sentiment}\n"
                f"- Outcomes: {r.outcomes}\n"
                f"- Follow-up actions: {r.follow_up_actions or 'None'}\n"
            )
            
        history_text = "\n".join(history_lines)
        
        prompt = f"""
        You are a healthcare CRM assistant analyzing meetings for Dr. {hcp_name}.
        Based on the meeting history below:
        1. Provide a concise summary of the interactions, noting any changes in sentiment, recurring topics, or key objections.
        2. Create a clean, chronological timeline of meetings.
        
        Make the summary look professional and structured using markdown headers and bullet points.
        
        Meeting History:
        {history_text}
        """
        
        llm = get_llm(temperature=0.2)
        res = llm.invoke(prompt)
        return res.content
    except Exception as e:
        return f"Error summarizing interactions: {str(e)}"
    finally:
        db.close()
