from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.eval_service import EvaluationService
from app.schemas.evaluation import EvaluationSummaryResponse

router = APIRouter()

@router.get("/summary", response_model=EvaluationSummaryResponse)
def get_evaluation_summary(db: Session = Depends(get_db)):
    return EvaluationService.compute_evaluation_metrics(db)

@router.post("/run", response_model=EvaluationSummaryResponse)
def trigger_evaluation_run(db: Session = Depends(get_db)):
    return EvaluationService.compute_evaluation_metrics(db)
