import sys
import os

# Append current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.config.config import settings
from backend.langgraph.tools import hcp_tools
from backend.langgraph.tools.search_interactions import search_interactions_tool
from backend.langgraph.tools.retrieve_hcp_history import retrieve_hcp_history_tool
from backend.langgraph.tools.summarize_interactions import summarize_interactions_tool
from backend.langgraph.tools.schedule_followup import schedule_followup_tool
from backend.langgraph.tools.next_best_action import next_best_action_tool

print("=== LANGGRAPH TOOLS WINDOWS LOCAL CHECK ===")
print(f"Loaded registered tools: {[t.name for t in hcp_tools]}\n")

# Verify API key presence
api_key_set = bool(settings.GROQ_API_KEY)
print(f"GROQ_API_KEY configured: {api_key_set}")
if not api_key_set:
    print("WARNING: GROQ_API_KEY is not configured in .env. LLM-based tools will fail or fall back.")

print("\n--- 1. Testing Database-only Tools ---")

# Search tool
print("\n[Tool: search_interactions_tool] - Searching for 'Jessica Vance'...")
try:
    search_res = search_interactions_tool.invoke({"hcp_name": "Jessica Vance"})
    print("Result:")
    print(search_res[:400] + "...")
    print("Database Search: SUCCESS")
except Exception as e:
    print(f"Database Search Error: {e}")

# History tool
print("\n[Tool: retrieve_hcp_history_tool] - Retrieving history for 'Dr. Jessica Vance'...")
try:
    history_res = retrieve_hcp_history_tool.invoke({"hcp_name": "Dr. Jessica Vance"})
    print("Result:")
    print(history_res[:400] + "...")
    print("HCP History Retrieval: SUCCESS")
except Exception as e:
    print(f"HCP History Retrieval Error: {e}")


print("\n--- 2. Testing AI/LLM-Synthesis Tools ---")

if not api_key_set:
    print("\nSkipping tool validation requiring Groq API because GROQ_API_KEY is missing/empty.")
else:
    # Summarize tool
    print("\n[Tool: summarize_interactions_tool] - Summarizing meetings...")
    try:
        summary_res = summarize_interactions_tool.invoke({"hcp_name": "Dr. Jessica Vance"})
        print("Result:")
        print(summary_res[:400] + "...")
        print("Summarization Tool: SUCCESS")
    except Exception as e:
        print(f"Summarization Tool Error: {e}")

    # Follow-up tool
    print("\n[Tool: schedule_followup_tool] - Scheduling follow-up...")
    try:
        followup_res = schedule_followup_tool.invoke({"hcp_name": "Dr. Jessica Vance"})
        print("Result:")
        print(followup_res[:400] + "...")
        print("Follow-up Scheduling Tool: SUCCESS")
    except Exception as e:
        print(f"Follow-up Scheduling Tool Error: {e}")

    # Next Best Action tool
    print("\n[Tool: next_best_action_tool] - Getting sales advice...")
    try:
        nba_res = next_best_action_tool.invoke({"hcp_name": "Dr. Jessica Vance"})
        print("Result:")
        print(nba_res[:400] + "...")
        print("Next Best Action Tool: SUCCESS")
    except Exception as e:
        print(f"Next Best Action Tool Error: {e}")

print("\n===========================================")
