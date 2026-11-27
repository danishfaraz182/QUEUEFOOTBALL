from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class ReviewCreate(BaseModel):
    incident_id: str
    reviewer_name: str = "VAR Reviewer"
    reviewer_verdict: str  # "Correct", "Incorrect", "Inconclusive", "More footage required"
    rule_reference: str = "IFAB Law 11"
    reviewer_confidence: str = "High"  # High, Medium, Low
    alternative_interpretation: Optional[str] = None
    notes: str = ""

class ReviewResponse(BaseModel):
    id: str
    incident_id: str
    reviewer_name: str
    reviewer_verdict: str
    rule_reference: str
    reviewer_confidence: str
    alternative_interpretation: Optional[str]
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}
