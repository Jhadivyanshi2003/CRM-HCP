from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date
from typing import List, Optional
from backend.models.interaction import HCPInteraction
from backend.schemas.interaction import HCPInteractionCreate, HCPInteractionUpdate

def create_interaction(db: Session, obj_in: HCPInteractionCreate) -> HCPInteraction:
    db_obj = HCPInteraction(
        hcp_name=obj_in.hcp_name,
        interaction_type=obj_in.interaction_type,
        meeting_date=obj_in.meeting_date,
        meeting_time=obj_in.meeting_time,
        attendees=obj_in.attendees,
        topics_discussed=obj_in.topics_discussed,
        materials_shared=obj_in.materials_shared,
        samples_distributed=obj_in.samples_distributed,
        observed_hcp_sentiment=obj_in.observed_hcp_sentiment,
        outcomes=obj_in.outcomes,
        follow_up_actions=obj_in.follow_up_actions,
        voice_notes=obj_in.voice_notes
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj

def get_interaction(db: Session, interaction_id: int) -> Optional[HCPInteraction]:
    return db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()

def get_interactions(
    db: Session,
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    meeting_date: Optional[date] = None,
    keyword: Optional[str] = None
) -> List[HCPInteraction]:
    query = db.query(HCPInteraction)
    if hcp_name:
        query = query.filter(HCPInteraction.hcp_name.ilike(f"%{hcp_name}%"))
    if interaction_type:
        query = query.filter(HCPInteraction.interaction_type.ilike(f"%{interaction_type}%"))
    if meeting_date:
        query = query.filter(HCPInteraction.meeting_date == meeting_date)
    if keyword:
        keyword_filter = or_(
            HCPInteraction.topics_discussed.ilike(f"%{keyword}%"),
            HCPInteraction.outcomes.ilike(f"%{keyword}%"),
            HCPInteraction.follow_up_actions.ilike(f"%{keyword}%"),
            HCPInteraction.materials_shared.ilike(f"%{keyword}%"),
            HCPInteraction.hcp_name.ilike(f"%{keyword}%")
        )
        query = query.filter(keyword_filter)

    return query.order_by(HCPInteraction.meeting_date.desc(), HCPInteraction.meeting_time.desc()).all()

def update_interaction(db: Session, db_obj: HCPInteraction, obj_in: HCPInteractionUpdate) -> HCPInteraction:
    update_data = obj_in.model_dump(exclude_unset=True)
    for field in update_data:
        setattr(db_obj, field, update_data[field])
    db.commit()
    db.refresh(db_obj)
    return db_obj

def delete_interaction(db: Session, interaction_id: int) -> bool:
    db_obj = db.query(HCPInteraction).filter(HCPInteraction.id == interaction_id).first()
    if not db_obj:
        return False
    db.delete(db_obj)
    db.commit()
    return True
