from typing import Dict, Any, Literal
from langchain_core.messages import AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from backend.langgraph.state import AgentState
from backend.langgraph.llm import get_llm
from backend.langgraph.tools import hcp_tools

# System prompt directing the agent's behavior
SYSTEM_PROMPT = """You are a professional AI-First CRM Healthcare Professional (HCP) Assistant.
You support medical representatives in recording and analyzing their HCP interactions.

You have access to 7 tools:
1. log_interaction_tool: Extract and save interactive data from notes.
2. edit_interaction_tool: Edit an existing interaction by ID.
3. search_interactions_tool: Find interactions based on keywords, name, type, date.
4. summarize_interactions_tool: Create text summaries and timelines for an HCP.
5. schedule_followup_tool: Recommend follow-up dates and reminders.
6. retrieve_hcp_history_tool: List topics, materials, and sentiment history.
7. next_best_action_tool: Advise on strategic selling points and objections.

Route user inquiries to the correct tool. If a tool returns data, explain it clearly to the user.
If they just want general healthcare representative advice, answer directly without tools.
"""

def agent_node(state: AgentState) -> Dict[str, Any]:
    """Execute the agent LLM decision."""
    messages = state["messages"]
    
    # Check if system message is already present
    has_system = False
    for msg in messages:
        if isinstance(msg, SystemMessage):
            has_system = True
            break
            
    if not has_system:
        # Prepend system instruction
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        
    llm = get_llm()
    llm_with_tools = llm.bind_tools(hcp_tools)
    
    try:
        response = llm_with_tools.invoke(messages)
    except Exception as e:
        # Graceful fallback response if API key fails or another error occurs
        response = AIMessage(
            content=f"I encountered an error connecting to the LLM Provider: {str(e)}. "
                    "Please ensure GROQ_API_KEY is configured correctly."
        )
    return {"messages": [response]}

def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
    """Conditional routing edge."""
    messages = state["messages"]
    last_message = messages[-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "__end__"

# Assemble the StateGraph
workflow = StateGraph(AgentState)

workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(hcp_tools))

workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "__end__": END
    }
)
workflow.add_edge("tools", "agent")

# Compile
graph = workflow.compile()
