from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.repository import IncidentRepository, VideoRepository
from app.services.report_service import ReportService
from app.schemas.incident import IncidentResponse, IncidentCreate, IncidentUpdate

router = APIRouter()

@router.get("", response_model=List[IncidentResponse])
def list_incidents(
    incident_type: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 50,
    skip: int = 0,
    db: Session = Depends(get_db)
):
    incidents = IncidentRepository.get_all(
        db,
        incident_type=incident_type,
        status=status,
        search=search,
        limit=limit,
        skip=skip
    )
    # Populate video_filename
    resp = []
    for inc in incidents:
        inc_dict = {
            "id": inc.id,
            "video_id": inc.video_id,
            "timestamp_sec": inc.timestamp_sec,
            "frame_index": inc.frame_index,
            "incident_type": inc.incident_type,
            "title": inc.title,
            "description": inc.description,
            "ai_assessment": inc.ai_assessment,
            "margin_meters": inc.margin_meters,
            "status": inc.status,
            "evidence_metadata": inc.evidence_metadata or {},
            "uncertainty_metadata": inc.uncertainty_metadata or {},
            "model_version": inc.model_version,
            "preview_frame_path": inc.preview_frame_path,
            "created_at": inc.created_at,
            "video_filename": inc.video.original_filename if inc.video else None
        }
        resp.append(IncidentResponse(**inc_dict))
    return resp

@router.get("/video/{video_id}", response_model=List[IncidentResponse])
def get_video_incidents(video_id: str, db: Session = Depends(get_db)):
    incidents = IncidentRepository.get_by_video(db, video_id)
    resp = []
    for inc in incidents:
        inc_dict = {
            "id": inc.id,
            "video_id": inc.video_id,
            "timestamp_sec": inc.timestamp_sec,
            "frame_index": inc.frame_index,
            "incident_type": inc.incident_type,
            "title": inc.title,
            "description": inc.description,
            "ai_assessment": inc.ai_assessment,
            "margin_meters": inc.margin_meters,
            "status": inc.status,
            "evidence_metadata": inc.evidence_metadata or {},
            "uncertainty_metadata": inc.uncertainty_metadata or {},
            "model_version": inc.model_version,
            "preview_frame_path": inc.preview_frame_path,
            "created_at": inc.created_at,
            "video_filename": inc.video.original_filename if inc.video else None
        }
        resp.append(IncidentResponse(**inc_dict))
    return resp

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    incident = IncidentRepository.get_by_id(db, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    inc_dict = {
        "id": incident.id,
        "video_id": incident.video_id,
        "timestamp_sec": incident.timestamp_sec,
        "frame_index": incident.frame_index,
        "incident_type": incident.incident_type,
        "title": incident.title,
        "description": incident.description,
        "ai_assessment": incident.ai_assessment,
        "margin_meters": incident.margin_meters,
        "status": incident.status,
        "evidence_metadata": incident.evidence_metadata or {},
        "uncertainty_metadata": incident.uncertainty_metadata or {},
        "model_version": incident.model_version,
        "preview_frame_path": incident.preview_frame_path,
        "created_at": incident.created_at,
        "video_filename": incident.video.original_filename if incident.video else None
    }
    return IncidentResponse(**inc_dict)

@router.post("", response_model=IncidentResponse)
def create_incident(req: IncidentCreate, db: Session = Depends(get_db)):
    video = VideoRepository.get_by_id(db, req.video_id)
    if not video:
        raise HTTPException(status_code=404, detail="Referenced video not found")

    created = IncidentRepository.create(db, req.model_dump())
    inc_dict = {
        "id": created.id,
        "video_id": created.video_id,
        "timestamp_sec": created.timestamp_sec,
        "frame_index": created.frame_index,
        "incident_type": created.incident_type,
        "title": created.title,
        "description": created.description,
        "ai_assessment": created.ai_assessment,
        "margin_meters": created.margin_meters,
        "status": created.status,
        "evidence_metadata": created.evidence_metadata or {},
        "uncertainty_metadata": created.uncertainty_metadata or {},
        "model_version": created.model_version,
        "preview_frame_path": created.preview_frame_path,
        "created_at": created.created_at,
        "video_filename": video.original_filename
    }
    return IncidentResponse(**inc_dict)

@router.put("/{incident_id}", response_model=IncidentResponse)
def update_incident(incident_id: str, req: IncidentUpdate, db: Session = Depends(get_db)):
    updated = IncidentRepository.update_assessment(db, incident_id, req.model_dump(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Incident not found")

    inc_dict = {
        "id": updated.id,
        "video_id": updated.video_id,
        "timestamp_sec": updated.timestamp_sec,
        "frame_index": updated.frame_index,
        "incident_type": updated.incident_type,
        "title": updated.title,
        "description": updated.description,
        "ai_assessment": updated.ai_assessment,
        "margin_meters": updated.margin_meters,
        "status": updated.status,
        "evidence_metadata": updated.evidence_metadata or {},
        "uncertainty_metadata": updated.uncertainty_metadata or {},
        "model_version": updated.model_version,
        "preview_frame_path": updated.preview_frame_path,
        "created_at": updated.created_at,
        "video_filename": updated.video.original_filename if updated.video else None
    }
    return IncidentResponse(**inc_dict)

@router.delete("/{incident_id}")
def delete_incident(incident_id: str, db: Session = Depends(get_db)):
    success = IncidentRepository.delete(db, incident_id)
    if not success:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {"status": "deleted", "incident_id": incident_id}

@router.get("/{incident_id}/report")
def export_incident_report(
    incident_id: str,
    format: str = Query("html", pattern="^(html|json|csv)$"),
    db: Session = Depends(get_db)
):
    """
    Exports decision audit report in HTML (printable to PDF), JSON, or CSV format.
    """
    try:
        if format == "html":
            html_content = ReportService.generate_html_report(db, incident_id)
            return Response(content=html_content, media_type="text/html")
        elif format == "json":
            json_data = ReportService.generate_json_report(db, incident_id)
            return json_data
        elif format == "csv":
            csv_content = ReportService.generate_csv_report(db, incident_id)
            return Response(
                content=csv_content,
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=incident_audit_{incident_id[:8]}.csv"}
            )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
