from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from models.database import get_db, HCPInteraction
from schemas.interaction import (
    InteractionCreate,
    InteractionUpdate,
    InteractionResponse,
    ChatMessage,
    ChatResponse,
)
from datetime import datetime

router = APIRouter()


# ─────────────────────────────────────────────
# REST ENDPOINTS (Form-based)
# ─────────────────────────────────────────────

@router.post("/interactions", response_model=InteractionResponse, tags=["Interactions"])
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """Create a new HCP interaction via the structured form."""
    interaction = HCPInteraction(**payload.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction


@router.get("/interactions", response_model=List[InteractionResponse], tags=["Interactions"])
def list_interactions(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """List all HCP interactions, newest first."""
    return (
        db.query(HCPInteraction)
        .order_by(HCPInteraction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/interactions/{interaction_id}", response_model=InteractionResponse, tags=["Interactions"])
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Get a specific interaction by ID."""
    interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.put("/interactions/{interaction_id}", response_model=InteractionResponse, tags=["Interactions"])
def update_interaction(
    interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)
):
    """Update an existing interaction (partial update)."""
    interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(interaction, key, value)

    interaction.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(interaction)
    return interaction


@router.delete("/interactions/{interaction_id}", tags=["Interactions"])
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """Delete an interaction by ID."""
    interaction = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"status": "success", "message": f"Interaction {interaction_id} deleted."}


@router.get("/interactions/hcp/{hcp_name}", response_model=List[InteractionResponse], tags=["Interactions"])
def get_interactions_by_hcp(hcp_name: str, db: Session = Depends(get_db)):
    """Get all interactions for a specific HCP."""
    return (
        db.query(HCPInteraction)
        .filter(HCPInteraction.hcp_name.ilike(f"%{hcp_name}%"))
        .order_by(HCPInteraction.interaction_date.desc())
        .all()
    )
