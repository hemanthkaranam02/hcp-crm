# HCP CRM – AI-First Log Interaction System

An AI-powered CRM module for pharmaceutical field representatives to log and manage interactions with Healthcare Professionals (HCPs). Built with **React + Redux** (frontend), **FastAPI + LangGraph** (backend), **Groq LLM**, and **PostgreSQL**.

---

## 🏗️ Architecture Overview

```
┌──────────────────────────────────────────┐
│           React Frontend (Port 3000)      │
│  ┌──────────────┐  ┌───────────────────┐  │
│  │  Form Screen │  │  AI Chat Panel    │  │
│  └──────┬───────┘  └────────┬──────────┘  │
└─────────┼────────────────────┼────────────┘
          │  REST API          │  /api/chat
          ▼                    ▼
┌──────────────────────────────────────────┐
│         FastAPI Backend (Port 8000)       │
│  ┌─────────────────────────────────────┐  │
│  │         LangGraph Agent             │  │
│  │  ┌──────────┐   ┌───────────────┐   │  │
│  │  │ Agent    │──▶│  Tool Node    │   │  │
│  │  │ (Groq    │◀──│  (5 Tools)    │   │  │
│  │  │ LLM)     │   └───────────────┘   │  │
│  │  └──────────┘                       │  │
│  └─────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │         PostgreSQL Database           │  │
│  └──────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

---

## 🤖 LangGraph Agent & 5 Tools

| # | Tool Name | Description |
|---|-----------|-------------|
| 1 | `log_interaction` | Saves a new HCP meeting; LLM extracts entities and summarizes notes |
| 2 | `edit_interaction` | Modifies an existing interaction by ID (partial update) |
| 3 | `get_hcp_history` | Fetches past interactions for a specific doctor |
| 4 | `suggest_followup` | AI-powered recommendations for next steps after a meeting |
| 5 | `analyze_sentiment` | Classifies HCP attitude (positive / neutral / negative) from notes |

### How the Agent Works
1. Sales rep types natural language in the chat (e.g., *"I met Dr. Patel today, discussed OncoDrug efficacy..."*)
2. The **LangGraph agent** receives the message
3. The **Groq LLM (gemma2-9b-it)** decides which tool to call
4. The **Tool Node** executes the tool (writes to DB, runs analysis, etc.)
5. The LLM generates a human-readable response back to the user

---

## 🚀 Setup & Running

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your DB credentials and Groq API key

# 5. Create the PostgreSQL database
psql -U postgres -c "CREATE DATABASE hcp_crm;"

# 6. Run the server
uvicorn main:app --reload --port 8000
```

Backend will be live at: **http://localhost:8000**
API Docs (Swagger): **http://localhost:8000/docs**

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will be live at: **http://localhost:3000**

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/interactions` | Create new interaction (form) |
| GET | `/api/interactions` | List all interactions |
| GET | `/api/interactions/{id}` | Get specific interaction |
| PUT | `/api/interactions/{id}` | Update interaction |
| DELETE | `/api/interactions/{id}` | Delete interaction |
| GET | `/api/interactions/hcp/{name}` | Get HCP history |
| POST | `/api/chat` | Send message to AI agent |

---

## 🗃️ Database Schema

**Table: `hcp_interactions`**

| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| hcp_name | String | Doctor/HCP name |
| interaction_type | String | Meeting/Call/Email/Conference/Virtual |
| interaction_date | DateTime | Date of meeting |
| attendees | Text | People present |
| topics_discussed | Text | Discussion notes |
| ai_summary | Text | LLM-generated summary |
| materials_shared | JSON | Brochures/materials list |
| samples_distributed | JSON | Drug samples given |
| sentiment | String | positive/neutral/negative |
| outcomes | Text | Meeting outcomes |
| follow_up_actions | Text | Next steps |
| ai_suggested_followups | JSON | AI recommendations |
| raw_chat_input | Text | Original chat text |

---

## 🔑 Environment Variables

```env
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/hcp_crm
GROQ_API_KEY=your_groq_api_key_here
```

Get your free Groq API key at: https://console.groq.com

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React, Redux, Google Inter font |
| Backend | Python, FastAPI |
| AI Agent | LangGraph |
| LLM | Groq – gemma2-9b-it |
| Database | PostgreSQL + SQLAlchemy |
| Styling | CSS with Google Inter font |
