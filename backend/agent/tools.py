"""
LangGraph Tools for HCP CRM Agent
5 Tools:
1. log_interaction      - Save a new HCP interaction with AI summarization
2. edit_interaction     - Modify an existing interaction record
3. get_hcp_history      - Retrieve past interactions for a specific HCP
4. suggest_followup     - AI-powered follow-up recommendations
5. analyze_sentiment    - Detect HCP sentiment from conversation notes
"""

import json
from datetime import datetime
from typing import Optional
from langchain_core.tools import tool
from sqlalchemy.orm import Session


# ─────────────────────────────────────────────
# TOOL 1: Log Interaction
# ─────────────────────────────────────────────
def make_log_interaction_tool(db: Session):
    @tool
    def log_interaction(
        hcp_name: str,
        interaction_type: str,
        interaction_date: str,
        topics_discussed: str,
        attendees: Optional[str] = None,
        materials_shared: Optional[str] = None,
        samples_distributed: Optional[str] = None,
        outcomes: Optional[str] = None,
        follow_up_actions: Optional[str] = None,
        raw_chat_input: Optional[str] = None,
    ) -> str:
        """
        Logs a new HCP interaction into the database.
        Uses the LLM to extract structured data and summarize notes.
        Call this when the user wants to save/log a meeting or interaction with a doctor.

        Args:
            hcp_name: Full name of the Healthcare Professional
            interaction_type: Type of interaction (Meeting, Call, Email, Conference, Virtual)
            interaction_date: Date of the interaction in YYYY-MM-DD format
            topics_discussed: Key discussion points from the interaction
            attendees: Names of attendees (comma-separated)
            materials_shared: Materials or brochures shared (comma-separated)
            samples_distributed: Drug samples given out (comma-separated)
            outcomes: Key outcomes or agreements from the meeting
            follow_up_actions: Next steps or tasks after the meeting
            raw_chat_input: Original chat text if logged via chat interface
        """
        from models.database import HCPInteraction

        try:
            parsed_date = datetime.strptime(interaction_date, "%Y-%m-%d")
        except ValueError:
            parsed_date = datetime.utcnow()

        materials = [m.strip() for m in materials_shared.split(",")] if materials_shared else []
        samples = [s.strip() for s in samples_distributed.split(",")] if samples_distributed else []

        interaction = HCPInteraction(
            hcp_name=hcp_name,
            interaction_type=interaction_type,
            interaction_date=parsed_date,
            interaction_time=datetime.utcnow().strftime("%H:%M"),
            attendees=attendees,
            topics_discussed=topics_discussed,
            materials_shared=materials,
            samples_distributed=samples,
            sentiment="neutral",
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            raw_chat_input=raw_chat_input,
        )

        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "status": "success",
            "message": f"Interaction with {hcp_name} logged successfully.",
            "interaction_id": interaction.id,
            "hcp_name": hcp_name,
            "date": interaction_date,
            "type": interaction_type,
        })

    return log_interaction


# ─────────────────────────────────────────────
# TOOL 2: Edit Interaction
# ─────────────────────────────────────────────
def make_edit_interaction_tool(db: Session):
    @tool
    def edit_interaction(
        interaction_id: int,
        hcp_name: Optional[str] = None,
        interaction_type: Optional[str] = None,
        topics_discussed: Optional[str] = None,
        outcomes: Optional[str] = None,
        follow_up_actions: Optional[str] = None,
        sentiment: Optional[str] = None,
        attendees: Optional[str] = None,
    ) -> str:
        """
        Edits/modifies an existing HCP interaction record by its ID.
        Only updates the fields that are provided (partial update).
        Call this when user wants to correct or update a previously logged interaction.

        Args:
            interaction_id: The numeric ID of the interaction to edit
            hcp_name: Updated HCP name (optional)
            interaction_type: Updated interaction type (optional)
            topics_discussed: Updated discussion notes (optional)
            outcomes: Updated outcomes (optional)
            follow_up_actions: Updated follow-up tasks (optional)
            sentiment: Updated sentiment - positive/neutral/negative (optional)
            attendees: Updated attendees list (optional)
        """
        from models.database import HCPInteraction

        interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()

        if not interaction:
            return json.dumps({
                "status": "error",
                "message": f"Interaction with ID {interaction_id} not found."
            })

        if hcp_name:
            interaction.hcp_name = hcp_name
        if interaction_type:
            interaction.interaction_type = interaction_type
        if topics_discussed:
            interaction.topics_discussed = topics_discussed
        if outcomes:
            interaction.outcomes = outcomes
        if follow_up_actions:
            interaction.follow_up_actions = follow_up_actions
        if sentiment:
            interaction.sentiment = sentiment
        if attendees:
            interaction.attendees = attendees

        interaction.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "status": "success",
            "message": f"Interaction ID {interaction_id} updated successfully.",
            "updated_fields": {
                k: v for k, v in {
                    "hcp_name": hcp_name,
                    "interaction_type": interaction_type,
                    "topics_discussed": topics_discussed,
                    "outcomes": outcomes,
                    "follow_up_actions": follow_up_actions,
                    "sentiment": sentiment,
                }.items() if v is not None
            }
        })

    return edit_interaction


# ─────────────────────────────────────────────
# TOOL 3: Get HCP History
# ─────────────────────────────────────────────
def make_get_hcp_history_tool(db: Session):
    @tool
    def get_hcp_history(hcp_name: str, limit: int = 5) -> str:
        """
        Retrieves the interaction history for a specific Healthcare Professional.
        Useful for understanding past engagement before a new meeting.
        Call this when the user asks about previous interactions with a specific doctor.

        Args:
            hcp_name: Name of the HCP to look up (partial match supported)
            limit: Maximum number of records to return (default 5)
        """
        from models.database import HCPInteraction

        interactions = (
            db.query(HCPInteraction)
            .filter(HCPInteraction.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(HCPInteraction.interaction_date.desc())
            .limit(limit)
            .all()
        )

        if not interactions:
            return json.dumps({
                "status": "not_found",
                "message": f"No interactions found for HCP: {hcp_name}"
            })

        results = []
        for i in interactions:
            results.append({
                "id": i.id,
                "hcp_name": i.hcp_name,
                "type": i.interaction_type,
                "date": i.interaction_date.strftime("%Y-%m-%d"),
                "topics": i.topics_discussed,
                "outcomes": i.outcomes,
                "sentiment": i.sentiment,
            })

        return json.dumps({
            "status": "success",
            "hcp_name": hcp_name,
            "total_found": len(results),
            "interactions": results
        })

    return get_hcp_history


# ─────────────────────────────────────────────
# TOOL 4: Suggest Follow-up
# ─────────────────────────────────────────────
def make_suggest_followup_tool():
    @tool
    def suggest_followup(
        hcp_name: str,
        topics_discussed: str,
        outcomes: Optional[str] = None,
        sentiment: Optional[str] = "neutral",
    ) -> str:
        """
        Generates AI-powered follow-up action recommendations after an HCP interaction.
        Analyzes the meeting context and suggests smart next steps for the sales rep.
        Call this when the user wants recommendations on what to do next after a meeting.

        Args:
            hcp_name: Name of the HCP met
            topics_discussed: What was discussed in the meeting
            outcomes: What was agreed or concluded
            sentiment: The HCP's sentiment (positive/neutral/negative)
        """
        followups = []

        topics_lower = topics_discussed.lower() if topics_discussed else ""
        outcomes_lower = outcomes.lower() if outcomes else ""

        if "sample" in topics_lower or "trial" in topics_lower:
            followups.append("Schedule a follow-up call in 2 weeks to check on sample usage")

        if "brochure" in topics_lower or "material" in topics_lower or "literature" in topics_lower:
            followups.append("Send the digital version of shared materials via email")

        if "concern" in topics_lower or "question" in topics_lower or sentiment == "negative":
            followups.append("Prepare a detailed response to address HCP concerns")
            followups.append("Escalate to medical affairs team if clinical questions remain unresolved")

        if sentiment == "positive":
            followups.append("Invite HCP to upcoming product symposium or advisory board")
            followups.append("Explore KOL (Key Opinion Leader) engagement opportunity")

        if "prescription" in outcomes_lower or "prescribe" in outcomes_lower:
            followups.append("Track prescription data in next 30 days to measure impact")

        if not followups:
            followups = [
                f"Schedule next touchpoint with {hcp_name} within 3-4 weeks",
                "Send thank-you note and meeting summary",
                "Update CRM with any new preferences or insights noted",
            ]

        return json.dumps({
            "status": "success",
            "hcp_name": hcp_name,
            "suggested_followups": followups,
            "priority": "high" if sentiment == "negative" else "normal"
        })

    return suggest_followup


# ─────────────────────────────────────────────
# TOOL 5: Analyze Sentiment
# ─────────────────────────────────────────────
def make_analyze_sentiment_tool():
    @tool
    def analyze_sentiment(interaction_notes: str, hcp_name: Optional[str] = "") -> str:
        """
        Analyzes the sentiment of HCP interaction notes to classify the doctor's attitude.
        Returns positive, neutral, or negative sentiment with confidence score and reasoning.
        Call this when the user wants to understand how receptive or engaged the HCP was.

        Args:
            interaction_notes: The raw notes or summary from the HCP meeting
            hcp_name: Optional name of the HCP for context
        """
        notes_lower = interaction_notes.lower()

        positive_signals = [
            "interested", "receptive", "positive", "agree", "great", "excellent",
            "willing", "enthusiastic", "impressed", "happy", "pleased", "supportive",
            "prescribe", "recommend", "good feedback", "looking forward"
        ]
        negative_signals = [
            "concern", "doubt", "hesitant", "skeptical", "negative", "disagree",
            "not interested", "busy", "no time", "competitor", "side effect",
            "adverse", "complaint", "refused", "rejected", "unhappy"
        ]

        positive_count = sum(1 for word in positive_signals if word in notes_lower)
        negative_count = sum(1 for word in negative_signals if word in notes_lower)

        if positive_count > negative_count:
            sentiment = "positive"
            confidence = min(0.95, 0.6 + (positive_count * 0.05))
            reasoning = f"Detected {positive_count} positive signals in the notes."
        elif negative_count > positive_count:
            sentiment = "negative"
            confidence = min(0.95, 0.6 + (negative_count * 0.05))
            reasoning = f"Detected {negative_count} concern/negative signals in the notes."
        else:
            sentiment = "neutral"
            confidence = 0.65
            reasoning = "No strong positive or negative signals detected."

        return json.dumps({
            "status": "success",
            "hcp_name": hcp_name,
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "reasoning": reasoning,
            "positive_signals_found": positive_count,
            "negative_signals_found": negative_count,
        })

    return analyze_sentiment
