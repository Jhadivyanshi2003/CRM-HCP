from langchain_core.tools import tool
import json
from backend.database.db import SessionLocal
from backend.services.interaction_service import get_interactions

@tool
def retrieve_hcp_history_tool(hcp_name: str) -> str:
    """Retrieve structured past meeting details, topics discussed, products/materials shared, and sentiment history for an HCP.
    Use this tool when the user asks for detailed history, sentiment history, or list of products discussed with an HCP.
    """
    db = SessionLocal()
    try:
        results = get_interactions(db, hcp_name=hcp_name)
        if not results:
            return f"No interaction history found for HCP '{hcp_name}'."
        
        topics = set()
        materials = set()
        samples = set()
        sentiment_history = []
        meetings = []
        
        # Sort by date descending
        results_desc = sorted(results, key=lambda x: (x.meeting_date, x.meeting_time), reverse=True)
        
        for r in results_desc:
            if r.topics_discussed:
                for t in r.topics_discussed.split(","):
                    t_clean = t.strip()
                    if t_clean:
                        topics.add(t_clean)
            if r.materials_shared:
                for m in r.materials_shared.split(","):
                    m_clean = m.strip()
                    if m_clean:
                        materials.add(m_clean)
            if r.samples_distributed:
                for s in r.samples_distributed.split(","):
                    s_clean = s.strip()
                    if s_clean:
                        samples.add(s_clean)
            
            sentiment_history.append({
                "date": str(r.meeting_date),
                "sentiment": r.observed_hcp_sentiment
            })
            meetings.append({
                "id": r.id,
                "date": str(r.meeting_date),
                "type": r.interaction_type,
                "sentiment": r.observed_hcp_sentiment,
                "topics": r.topics_discussed,
                "outcomes": r.outcomes
            })
            
        summary = {
            "hcp_name": hcp_name,
            "total_interactions": len(results),
            "all_topics_discussed": list(topics),
            "all_materials_shared": list(materials),
            "all_samples_distributed": list(samples),
            "sentiment_trends": sentiment_history,
            "recent_meetings": meetings
        }
        
        return json.dumps(summary)
    except Exception as e:
        return f"Error retrieving history: {str(e)}"
    finally:
        db.close()
