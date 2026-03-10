"""
LangGraph Agent Graph for HCP CRM
Manages the AI-first conversational interface for logging HCP interactions.

Flow:
  User Message → Agent Node (LLM decides) → Tool Node (executes tool) → Agent Node → Response
"""

import os
import json
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import operator
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

SYSTEM_PROMPT = """You are an AI assistant embedded in a pharmaceutical CRM system. 
Your role is to help field sales representatives log, manage, and analyze their interactions 
with Healthcare Professionals (HCPs) such as doctors, pharmacists, and hospital staff.

You have access to the following tools:
1. log_interaction     - Save a new meeting/call/interaction with an HCP
2. edit_interaction    - Update or correct an existing interaction record
3. get_hcp_history     - Look up past interactions with a specific doctor
4. suggest_followup    - Get AI-powered recommendations for next steps
5. analyze_sentiment   - Determine how receptive/positive the HCP was

INSTRUCTIONS:
- Always be professional and concise.
- When a user describes a meeting (e.g., "I met Dr. Smith today..."), extract all relevant details
  and use the log_interaction tool to save it.
- If interaction details are missing, ask for them one at a time.
- After logging, always call suggest_followup and analyze_sentiment automatically.
- Format dates as YYYY-MM-DD.
- Interaction types: Meeting, Call, Email, Conference, Virtual.
- Sentiments: positive, neutral, negative.
"""


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]


def create_agent_graph(tools: list):
    """
    Creates and compiles the LangGraph agent graph.
    The graph has two nodes:
      - 'agent'  : The LLM that decides what to do
      - 'tools'  : Executes the chosen tool
    """

    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model="llama-3.3-70b-versatile",
        temperature=0.2,
    )

    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState):
        """LLM decides: respond directly OR call a tool."""
        messages = state["messages"]

        # Inject system prompt if this is the first message
        if not any(isinstance(m, SystemMessage) for m in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        """Router: if last message has tool calls, go to tools node, else END."""
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    # Build the graph
    tool_node = ToolNode(tools)

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


def run_agent(graph, user_message: str, conversation_history: list) -> dict:
    """
    Runs the compiled LangGraph agent with a user message.
    Returns the AI reply and any action taken.
    """
    # Convert conversation history to LangChain messages
    messages = []
    for msg in conversation_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=user_message))

    # Run the graph
    result = graph.invoke({"messages": messages})

    # Extract the final AI response
    final_messages = result["messages"]
    ai_response = ""
    action_taken = None

    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage) and msg.content:
            ai_response = msg.content
            break

    # Check if any tools were called
    for msg in final_messages:
        if isinstance(msg, AIMessage) and hasattr(msg, "tool_calls") and msg.tool_calls:
            action_taken = msg.tool_calls[0]["name"] if msg.tool_calls else None
            break

    # Update conversation history
    updated_history = conversation_history + [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": ai_response},
    ]

    return {
        "reply": ai_response,
        "action_taken": action_taken,
        "conversation_history": updated_history,
    }
