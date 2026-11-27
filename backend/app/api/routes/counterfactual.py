from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.repository import CounterfactualRepository, IncidentRepository
from app.services.counterfactual_service import CounterfactualService
from app.schemas.counterfactual import CounterfactualReport, ScenarioRunRequest, ScenarioItem

router = APIRouter()

@router.post("/incidents/{incident_id}/counterfactual", response_model=CounterfactualReport)
def run_counterfactual(
    incident_id: str,
    req: Optional[ScenarioRunRequest] = None,
    db: Session = Depends(get_db)
):
    try:
        custom_pass = req.custom_pass_frame if req else None
        report = CounterfactualService.run_incident_counterfactual(
            db=db,
            incident_id=incident_id,
            custom_pass_frame=custom_pass
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/incidents/{incident_id}/scenarios", response_model=List[ScenarioItem])
def get_scenarios(incident_id: str, db: Session = Depends(get_db)):
    scenarios = CounterfactualRepository.get_by_incident(db, incident_id)
    return [
        ScenarioItem(
            id=s.id,
            scenario_name=s.scenario_name,
            frame_index=0,
            frame_offset=s.frame_offset,
            timing_offset_ms=s.timing_offset_ms,
            position_perturbation_m=s.position_perturbation_m,
            computed_margin_m=s.computed_margin_m,
            is_offside=s.is_offside,
            result_changed=s.result_changed,
            is_hypothetical=s.is_hypothetical,
            rationale=s.rationale
        )
        for s in scenarios
    ]
