from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import get_db
from schemas.interaction import ChatMessage, ChatResponse
from agent.graph import create_agent_graph, run_agent
from agent.tools import (
    make_log_interaction_tool,
    make_edit_interaction_tool,
    make_get_hcp_history_tool,
    make_suggest_followup_tool,
    make_analyze_sentiment_tool,
)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, tags=["AI Chat"])
def chat_with_agent(payload: ChatMessage, db: Session = Depends(get_db)):
    """
    Conversational AI endpoint powered by LangGraph + Groq (gemma2-9b-it).
    The agent can log interactions, suggest follow-ups, analyze sentiment, and more
    based on natural language input from the sales rep.
    """
    try:
        # Build all 5 tools with DB session injected
        tools = [
            make_log_interaction_tool(db),
            make_edit_interaction_tool(db),
            make_get_hcp_history_tool(db),
            make_suggest_followup_tool(),
            make_analyze_sentiment_tool(),
        ]

        # Compile the LangGraph agent
        graph = create_agent_graph(tools)

        # Run the agent
        result = run_agent(
            graph=graph,
            user_message=payload.message,
            conversation_history=payload.conversation_history or [],
        )

        return ChatResponse(
            reply=result["reply"],
            action_taken=result.get("action_taken"),
            conversation_history=result["conversation_history"],
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")
