from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from backend.database.db import get_db
from backend.schemas.interaction import HCPInteractionCreate, HCPInteractionUpdate, HCPInteractionResponse
from backend.services import interaction_service

router = APIRouter(prefix="/interaction", tags=["Interactions"])

@router.post("", response_model=HCPInteractionResponse, status_code=status.HTTP_201_CREATED)
def create_interaction_endpoint(
    obj_in: HCPInteractionCreate, 
    db: Session = Depends(get_db)
):
    """Create a new HCP interaction record using structured fields."""
    try:
        return interaction_service.create_interaction(db, obj_in)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create interaction: {str(e)}"
        )

@router.get("", response_model=List[HCPInteractionResponse])
def read_interactions_endpoint(
    hcp_name: Optional[str] = Query(None, description="Filter by HCP Name"),
    interaction_type: Optional[str] = Query(None, description="Filter by Interaction Type"),
    meeting_date: Optional[date] = Query(None, description="Filter by Meeting Date (YYYY-MM-DD)"),
    keyword: Optional[str] = Query(None, description="Keyword search in topics/outcomes/comments"),
    db: Session = Depends(get_db)
):
    """Retrieve all interactions, with optional search and filters."""
    try:
        return interaction_service.get_interactions(
            db, hcp_name=hcp_name, interaction_type=interaction_type, meeting_date=meeting_date, keyword=keyword
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )

@router.get("/{id}", response_model=HCPInteractionResponse)
def read_interaction_by_id_endpoint(
    id: int, 
    db: Session = Depends(get_db)
):
    """Retrieve details of a specific interaction by ID."""
    db_obj = interaction_service.get_interaction(db, id)
    if not db_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {id} not found."
        )
    return db_obj

@router.put("/{id}", response_model=HCPInteractionResponse)
def update_interaction_endpoint(
    id: int, 
    obj_in: HCPInteractionUpdate, 
    db: Session = Depends(get_db)
):
    """Update a specific interaction record by ID."""
    db_obj = interaction_service.get_interaction(db, id)
    if not db_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {id} not found."
        )
    try:
        return interaction_service.update_interaction(db, db_obj, obj_in)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update interaction: {str(e)}"
        )

@router.delete("/{id}", status_code=status.HTTP_200_OK)
def delete_interaction_endpoint(
    id: int, 
    db: Session = Depends(get_db)
):
    """Delete a specific interaction record by ID."""
    success = interaction_service.delete_interaction(db, id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction with ID {id} not found."
        )
    return {"status": "success", "message": f"Interaction {id} deleted successfully."}
