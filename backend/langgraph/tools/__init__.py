from backend.langgraph.tools.log_interaction import log_interaction_tool
from backend.langgraph.tools.edit_interaction import edit_interaction_tool
from backend.langgraph.tools.search_interactions import search_interactions_tool
from backend.langgraph.tools.summarize_interactions import summarize_interactions_tool
from backend.langgraph.tools.schedule_followup import schedule_followup_tool
from backend.langgraph.tools.retrieve_hcp_history import retrieve_hcp_history_tool
from backend.langgraph.tools.next_best_action import next_best_action_tool

# Export the list of all tools
hcp_tools = [
    log_interaction_tool,
    edit_interaction_tool,
    search_interactions_tool,
    summarize_interactions_tool,
    schedule_followup_tool,
    retrieve_hcp_history_tool,
    next_best_action_tool
]

__all__ = [
    "hcp_tools",
    "log_interaction_tool",
    "edit_interaction_tool",
    "search_interactions_tool",
    "summarize_interactions_tool",
    "schedule_followup_tool",
    "retrieve_hcp_history_tool",
    "next_best_action_tool"
]
