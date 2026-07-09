# AI-First CRM Healthcare Professional (HCP) Module

An AI-First Customer Relationship Management (CRM) Healthcare Professional (HCP) Portal designed for Medical Representatives. It provides two methods for logging physician meetings: a traditional structured form (Method 1) and a conversational natural-language AI Assistant (Method 2) powered by a LangGraph StateGraph agent and Groq LLMs.

![Salesforce CRM Portal Mockup](./screenshot.png)

---

## Folder Structure

```text
AI FIRST CRM HCP Module/
├── backend/
│   ├── config/
│   │   └── config.py               # Pydantic Settings
│   ├── database/
│   │   └── db.py                   # SQLAlchemy Base, Engine, and Sessions
│   ├── models/
│   │   └── interaction.py          # HCPInteraction SQLAlchemy model
│   ├── schemas/
│   │   └── interaction.py          # Pydantic schemas (create, update, response)
│   ├── services/
│   │   └── interaction_service.py   # Database CRUD helper services
│   ├── routers/
│   │   ├── interaction_router.py   # CRUD REST APIs
│   │   ├── chat_router.py          # /chat endpoint integrating LangGraph Agent
│   │   └── analytics_router.py     # Endpoints for summary, followup, and history
│   ├── langgraph/
│   │   ├── tools/                  # 7 agentic core tools
│   │   │   ├── __init__.py
│   │   │   ├── log_interaction.py
│   │   │   ├── edit_interaction.py
│   │   │   ├── search_interactions.py
│   │   │   ├── summarize_interactions.py
│   │   │   ├── schedule_followup.py
│   │   │   ├── retrieve_hcp_history.py
│   │   │   └── next_best_action.py
│   │   ├── state.py                # LangGraph AgentState TypedDict
│   │   ├── llm.py                  # ChatGroq LLM client instantiation
│   │   └── graph.py                # StateGraph compilation & edge routing
│   ├── verify_local.py             # Database & Schema local validation script
│   ├── main.py                     # Entry point (auto-creates tables and seeds 20 records)
│   ├── requirements.txt            # Python dependencies
│   └── .env                        # Backend environment configuration
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx          # Salesforce Lightning-style navbar
│   │   │   ├── InteractionForm.jsx # Structured Form logging
│   │   │   ├── ChatPanel.jsx       # Conversational AI Assistant
│   │   │   └── HistoryTable.jsx    # bottom history log & AI action modals
│   │   ├── redux/
│   │   │   ├── store.js            # Redux store
│   │   │   ├── interactionSlice.js # Interactions entity state
│   │   │   └── chatSlice.js        # Einstein agent chat memory
│   │   ├── services/
│   │   │   └── api.js              # Axios network client
│   │   ├── App.jsx                 # Main layout grids & notifications
│   │   ├── index.css               # Reset and Global CSS
│   │   └── main.jsx                # Redux / Theme initialization
│   ├── index.html                  # Embeds Google Inter Font
│   └── vite.config.js              # Vite server port bindings (3000)
├── .env.example                    # Template environment credentials configuration
├── .env                            # Environment credentials configuration
└── README.md                       # Documentation
```

---

## Architecture Diagram

```mermaid
graph TD
    UserInterface[React 19 / MUI Frontend] <-->|JSON REST APIs / Axios| FastAPI[FastAPI Server]
    FastAPI <-->|SQLAlchemy ORM| Postgres[(PostgreSQL DB)]
    FastAPI <-->|Invoke Agent| LangGraphAgent[LangGraph StateGraph Agent]
    
    subgraph Agentic Pipeline
        LangGraphAgent -->|1. Intent Detection| LLMCheck[Groq LLM - gemma2-9b-it]
        LLMCheck -->|2. Tool Selection| ToolsRouter{Conditional Routing}
        ToolsRouter -->|Select & Execute| ToolNode[Tool Execution Node]
        
        subgraph Registered Tools
            ToolNode --> log_tool[log_interaction_tool]
            ToolNode --> edit_tool[edit_interaction_tool]
            ToolNode --> search_tool[search_interactions_tool]
            ToolNode --> sum_tool[summarize_interactions_tool]
            ToolNode --> sched_tool[schedule_followup_tool]
            ToolNode --> hist_tool[retrieve_hcp_history_tool]
            ToolNode --> action_tool[next_best_action_tool]
        end
        
        log_tool & edit_tool & search_tool & sum_tool & sched_tool & hist_tool & action_tool -->|DB Operations| Postgres
        log_tool & sum_tool & sched_tool & action_tool -->|LLM Synthesis| Groq[Groq API]
    end
```

---

## LangGraph StateGraph Explanation

The module uses a cyclic **LangGraph StateGraph** to manage complex, multi-turn representative conversations:
1. **Agent Node**: Processes the conversation history. It binds the 7 required tools to `ChatGroq`.
2. **Conditional Routing**: Analyzes if the LLM output contains `tool_calls`.
   - If a tool is requested, the graph transitions to the **Tools Node** to run the tool (database access / LLM sub-extraction).
   - If no tool is requested, the graph stops and returns the text response.
3. **Looping**: After running a tool, the output is fed back to the **Agent Node** so the agent can synthesize the output and present a cohesive response to the representative.

---

## API Documentation

### Structured Interaction Logs
* **GET `/interaction`**: Fetch a list of interaction logs (supports search via `keyword`, `hcp_name`, and `interaction_type` filters).
* **POST `/interaction`**: Create a structured log record from fields.
* **GET `/interaction/{id}`**: Get full details for a specific record.
* **PUT `/interaction/{id}`**: Update specific fields of an interaction.
* **DELETE `/interaction/{id}`**: Delete a logged record.

### Conversational AI
* **POST `/chat`**: Send a natural language prompt with historical messages. Evaluated by LangGraph. Returns agent text response and metadata about executed tools.

### Analytics & Insight Engines
* **POST `/summary`**: Summarizes all past interactions for a doctor and prints a chronological timeline.
* **POST `/followup`**: Recommends next tasks (dates, reminders) based on previous outcomes.
* **GET `/history/{hcp}`**: Returns structured topics, materials shared, and sentiment trends.

---

## Windows Local Setup Instructions

Follow these step-by-step instructions to run the application locally on Windows.

### Step 1: Run PostgreSQL
1. Ensure your locally installed PostgreSQL database is running on port `5432`.
2. Open PgAdmin or run `psql` and create a database named `crm_db`:
   ```sql
   CREATE DATABASE crm_db;
   ```

### Step 2: Configure Environment Variables
1. Open the `.env` file in the project root directory.
2. Open the `.env` file in the `backend/` directory.
3. Configure the database connection string and your Groq credentials:
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/crm_db
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL=gemma2-9b-it
   ```

### Step 3: Set Up & Start Backend (FastAPI)
1. Open a new PowerShell terminal and navigate to the project root:
   ```powershell
   cd "c:\Users\Divyanshi Jha\Desktop\AI FIRST CRM HCP Module"
   ```
2. Install Python dependencies:
   ```powershell
   pip install -r backend/requirements.txt
   ```
3. Verify local database connectivity and run SQLAlchemy migrations:
   ```powershell
   python backend/verify_local.py
   ```
4. Start the FastAPI server using Uvicorn:
   ```powershell
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
   ```
   *Note: On startup, the backend automatically seeds 20 realistic HCP records to the PostgreSQL database if it is empty.*

### Step 4: Set Up & Start Frontend (React)
1. Open a second PowerShell terminal and navigate to the `frontend/` directory:
   ```powershell
   cd "c:\Users\Divyanshi Jha\Desktop\AI FIRST CRM HCP Module\frontend"
   ```
2. Install Node dependencies:
   ```powershell
   npm install
   ```
3. Start the Vite React development server:
   ```powershell
   npm run dev
   ```
4. Open your browser and navigate to [http://localhost:3000](http://localhost:3000) to view the portal.

---

## Troubleshooting Connection Checks
- **FastAPI Port Conflicts**: If port `8000` is in use, modify the launch command or `.env` variable, e.g., `--port 8001`.
- **React Port Binding**: If port `3000` is blocked, Vite will output the fallback port in the terminal (e.g. `3001`). Update `VITE_API_URL` if the backend port has shifted.
