from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from app.db.models import Video, Incident, CounterfactualScenario, Review, EvaluationRun

class VideoRepository:
    @staticmethod
    def create(db: Session, video_data: Dict[str, Any]) -> Video:
        video = Video(**video_data)
        db.add(video)
        db.commit()
        db.refresh(video)
        return video

    @staticmethod
    def get_by_id(db: Session, video_id: str) -> Optional[Video]:
        return db.query(Video).filter(Video.id == video_id).first()

    @staticmethod
    def get_all(db: Session, limit: int = 50, skip: int = 0) -> List[Video]:
        return db.query(Video).order_by(Video.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_status(db: Session, video_id: str, status: str, progress: int = 0, error: Optional[str] = None) -> Optional[Video]:
        video = VideoRepository.get_by_id(db, video_id)
        if video:
            video.processing_status = status
            video.progress_pct = progress
            if error is not None:
                video.error_message = error
            db.commit()
            db.refresh(video)
        return video

    @staticmethod
    def update_calibration(db: Session, video_id: str, calibration_data: Dict[str, Any]) -> Optional[Video]:
        video = VideoRepository.get_by_id(db, video_id)
        if video:
            video.calibration_data = calibration_data
            db.commit()
            db.refresh(video)
        return video

    @staticmethod
    def delete(db: Session, video_id: str) -> bool:
        video = VideoRepository.get_by_id(db, video_id)
        if video:
            db.delete(video)
            db.commit()
            return True
        return False

class IncidentRepository:
    @staticmethod
    def create(db: Session, incident_data: Dict[str, Any]) -> Incident:
        incident = Incident(**incident_data)
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident

    @staticmethod
    def get_by_id(db: Session, incident_id: str) -> Optional[Incident]:
        return db.query(Incident).filter(Incident.id == incident_id).first()

    @staticmethod
    def get_by_video(db: Session, video_id: str) -> List[Incident]:
        return db.query(Incident).filter(Incident.video_id == video_id).order_by(Incident.frame_index.asc()).all()

    @staticmethod
    def get_all(
        db: Session,
        incident_type: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 50,
        skip: int = 0
    ) -> List[Incident]:
        query = db.query(Incident).join(Video)
        if incident_type:
            query = query.filter(Incident.incident_type == incident_type)
        if status:
            query = query.filter(Incident.status == status)
        if search:
            search_fmt = f"%{search}%"
            query = query.filter((Incident.title.ilike(search_fmt)) | (Video.original_filename.ilike(search_fmt)))
        return query.order_by(Incident.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def update_assessment(db: Session, incident_id: str, update_data: Dict[str, Any]) -> Optional[Incident]:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if incident:
            for key, value in update_data.items():
                if hasattr(incident, key):
                    setattr(incident, key, value)
            db.commit()
            db.refresh(incident)
        return incident

    @staticmethod
    def delete(db: Session, incident_id: str) -> bool:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if incident:
            db.delete(incident)
            db.commit()
            return True
        return False

class CounterfactualRepository:
    @staticmethod
    def bulk_create(db: Session, incident_id: str, scenarios: List[Dict[str, Any]]) -> List[CounterfactualScenario]:
        # Delete existing scenarios for this incident
        db.query(CounterfactualScenario).filter(CounterfactualScenario.incident_id == incident_id).delete()
        
        created = []
        for s in scenarios:
            sc = CounterfactualScenario(incident_id=incident_id, **s)
            db.add(sc)
            created.append(sc)
        db.commit()
        return created

    @staticmethod
    def get_by_incident(db: Session, incident_id: str) -> List[CounterfactualScenario]:
        return db.query(CounterfactualScenario).filter(CounterfactualScenario.incident_id == incident_id).order_by(CounterfactualScenario.frame_offset.asc()).all()

class ReviewRepository:
    @staticmethod
    def create(db: Session, review_data: Dict[str, Any]) -> Review:
        review = Review(**review_data)
        db.add(review)
        
        # Update incident status to reviewed_by_human
        incident = db.query(Incident).filter(Incident.id == review.incident_id).first()
        if incident:
            incident.status = "reviewed_by_human"
        
        db.commit()
        db.refresh(review)
        return review

    @staticmethod
    def get_by_incident(db: Session, incident_id: str) -> List[Review]:
        return db.query(Review).filter(Review.incident_id == incident_id).order_by(Review.created_at.desc()).all()

class EvaluationRepository:
    @staticmethod
    def create(db: Session, eval_data: Dict[str, Any]) -> EvaluationRun:
        eval_run = EvaluationRun(**eval_data)
        db.add(eval_run)
        db.commit()
        db.refresh(eval_run)
        return eval_run

    @staticmethod
    def get_latest(db: Session) -> Optional[EvaluationRun]:
        return db.query(EvaluationRun).order_by(EvaluationRun.created_at.desc()).first()

    @staticmethod
    def get_all(db: Session, limit: int = 20) -> List[EvaluationRun]:
        return db.query(EvaluationRun).order_by(EvaluationRun.created_at.desc()).limit(limit).all()
