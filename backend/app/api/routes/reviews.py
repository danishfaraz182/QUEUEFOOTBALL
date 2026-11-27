from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.repository import ReviewRepository, IncidentRepository
from app.schemas.review import ReviewResponse, ReviewCreate

router = APIRouter()

@router.post("/incidents/{incident_id}/review", response_model=ReviewResponse)
def submit_review(
    incident_id: str,
    req: ReviewCreate,
    db: Session = Depends(get_db)
):
    incident = IncidentRepository.get_by_id(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    review_data = req.model_dump()
    review_data["incident_id"] = incident_id
    created = ReviewRepository.create(db, review_data)
    return created

@router.get("/incidents/{incident_id}/reviews", response_model=List[ReviewResponse])
def get_incident_reviews(incident_id: str, db: Session = Depends(get_db)):
    return ReviewRepository.get_by_incident(db, incident_id)
