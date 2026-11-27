import json
import csv
import io
from typing import Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.repository import IncidentRepository, VideoRepository, CounterfactualRepository, ReviewRepository

class ReportService:
    @staticmethod
    def generate_html_report(db: Session, incident_id: str) -> str:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found.")

        video = VideoRepository.get_by_id(db, incident.video_id)
        scenarios = CounterfactualRepository.get_by_incident(db, incident_id)
        reviews = ReviewRepository.get_by_incident(db, incident_id)
        latest_review = reviews[0] if reviews else None

        ev = incident.evidence_metadata or {}
        unc = incident.uncertainty_metadata or {}

        # Build scenario rows HTML
        scenario_rows = ""
        for s in scenarios:
            row_class = "changed" if s.result_changed else "normal"
            badge = '<span class="badge red">Offside</span>' if s.is_offside else '<span class="badge lime">Onside</span>'
            changed_badge = '<span class="badge amber">FLIPPED</span>' if s.result_changed else '<span class="badge text-dim">Maintained</span>'
            scenario_rows += f"""
            <tr class="{row_class}">
                <td><strong>{s.scenario_name}</strong></td>
                <td>{s.frame_offset:+d} ({s.timing_offset_ms:+.1f}ms)</td>
                <td>{s.position_perturbation_m:+.2f}m</td>
                <td>{s.computed_margin_m:+.3f}m</td>
                <td>{badge}</td>
                <td>{changed_badge}</td>
                <td class="dim-text">{s.rationale}</td>
            </tr>
            """

        review_section = ""
        if latest_review:
            review_section = f"""
            <div class="card reviewer-card">
                <h3>Human Decision Audit</h3>
                <div class="grid-2">
                    <div><strong>Reviewer:</strong> {latest_review.reviewer_name}</div>
                    <div><strong>Review Timestamp:</strong> {latest_review.created_at.strftime('%Y-%m-%d %H:%M:%S UTC')}</div>
                    <div><strong>Official Verdict:</strong> <span class="badge lime">{latest_review.reviewer_verdict}</span></div>
                    <div><strong>Applicable Law:</strong> {latest_review.rule_reference}</div>
                    <div><strong>Reviewer Confidence:</strong> {latest_review.reviewer_confidence}</div>
                </div>
                <div style="margin-top: 12px;"><strong>Reviewer Notes:</strong> {latest_review.notes or 'None recorded.'}</div>
            </div>
            """
        else:
            review_section = """
            <div class="card" style="border-left: 4px solid #FFB547;">
                <h3>Human Decision Audit</h3>
                <p class="dim-text">Status: <strong>Preliminary AI Assessment</strong> — Not yet audited by authorized human official.</p>
            </div>
            """

        limitations_html = ""
        limits = ev.get("limitations", [])
        if limits:
            limitations_html = "<ul>" + "".join(f"<li>{l}</li>" for l in limits) + "</ul>"
        else:
            limitations_html = "<p class='dim-text'>No exceptional geometric limitations recorded for this incident.</p>"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>RefVision AI — Incident Decision Audit Report #{incident.id[:8]}</title>
    <style>
        body {{
            background: #08110F;
            color: #F2F7F3;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 40px;
        }}
        .header {{
            border-bottom: 2px solid #263A30;
            padding-bottom: 20px;
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .logo {{
            font-size: 26px;
            font-weight: 800;
            letter-spacing: -0.5px;
            color: #C8FF3D;
        }}
        .tagline {{
            color: #9AAEA3;
            font-size: 13px;
        }}
        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }}
        .card {{
            background: #101F1A;
            border: 1px solid #263A30;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 24px;
        }}
        h2, h3 {{
            color: #F2F7F3;
            margin-top: 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
            margin-top: 10px;
        }}
        th, td {{
            text-align: left;
            padding: 10px 12px;
            border-bottom: 1px solid #263A30;
        }}
        th {{
            color: #9AAEA3;
            background: #0B3D2E;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }}
        .badge.lime {{ background: rgba(200, 255, 61, 0.15); color: #C8FF3D; border: 1px solid #C8FF3D; }}
        .badge.amber {{ background: rgba(255, 181, 71, 0.15); color: #FFB547; border: 1px solid #FFB547; }}
        .badge.red {{ background: rgba(255, 93, 99, 0.15); color: #FF5D63; border: 1px solid #FF5D63; }}
        .badge.text-dim {{ background: #263A30; color: #9AAEA3; }}
        .dim-text {{ color: #9AAEA3; }}
        .changed {{ background: rgba(255, 181, 71, 0.05); }}
        @media print {{
            body {{ background: #ffffff; color: #000000; padding: 20px; }}
            .card {{ background: #f8f9fa; border: 1px solid #ccc; color: #000; }}
            th {{ background: #e9ecef; color: #000; }}
            td {{ border-bottom: 1px solid #ddd; color: #000; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <div class="logo">⚡ RefVision AI</div>
            <div class="tagline">Every Frame Matters. Every Decision Has Evidence.</div>
        </div>
        <div style="text-align: right;">
            <div><strong>Incident ID:</strong> {incident.id}</div>
            <div class="dim-text">Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}</div>
        </div>
    </div>

    <div class="grid-2">
        <div class="card">
            <h3>Incident Metadata</h3>
            <div><strong>Video:</strong> {video.original_filename if video else 'Unknown'}</div>
            <div><strong>Category:</strong> {incident.incident_type.upper()}</div>
            <div><strong>Event Frame:</strong> #{incident.frame_index} ({incident.timestamp_sec:.2f}s)</div>
            <div><strong>Applicable Law:</strong> {ev.get('law_reference', 'IFAB Laws of the Game')}</div>
            <div><strong>System Status:</strong> <span class="badge amber">{incident.status}</span></div>
        </div>
        <div class="card">
            <h3>Primary AI Assessment</h3>
            <div><strong>Finding:</strong> <span class="badge lime" style="font-size: 14px;">{incident.ai_assessment}</span></div>
            <div><strong>Estimated Margin:</strong> {f'{incident.margin_meters:+.3f}m' if incident.margin_meters is not None else 'N/A'}</div>
            <div><strong>Positional Uncertainty:</strong> ±{unc.get('uncertainty_radius_m', 0.20):.2f}m</div>
            <div><strong>Timing Sensitivity:</strong> {unc.get('timing_sensitivity', 'Moderate')}</div>
            <div><strong>Model Pipeline:</strong> {incident.model_version}</div>
        </div>
    </div>

    {review_section}

    <div class="card">
        <h3>Counterfactual Decision Sensitivity Replay</h3>
        <p class="dim-text">
            RefVision AI evaluates how stable this decision is under plausible video shutter exposure timing (±1 to ±2 frames)
            and player localization uncertainty (±15cm to ±30cm).
        </p>
        <div style="margin-bottom: 12px;">
            <strong>Stability Score:</strong> <span class="badge lime">{unc.get('stability_score_pct', 85.0)}%</span>
            &nbsp;&nbsp;
            <strong>Classification:</strong> <span class="badge amber">{unc.get('stability_classification', 'Stable Decision')}</span>
        </div>
        <table>
            <thead>
                <tr>
                    <th>Scenario</th>
                    <th>Timing Offset</th>
                    <th>Position Perturbation</th>
                    <th>Computed Margin</th>
                    <th>Assessment</th>
                    <th>Result Delta</th>
                    <th>Scientific Rationale</th>
                </tr>
            </thead>
            <tbody>
                {scenario_rows if scenario_rows else "<tr><td colspan='7' class='dim-text'>No counterfactual scenarios recorded yet.</td></tr>"}
            </tbody>
        </table>
    </div>

    <div class="card">
        <h3>Known Evidence Limitations & Assumptions</h3>
        {limitations_html}
    </div>

    <div style="text-align: center; margin-top: 40px; font-size: 12px; color: #9AAEA3;">
        RefVision AI Research Decision Support System — Calibrated against IFAB Laws of the Game.
    </div>
</body>
</html>
"""
        return html

    @staticmethod
    def generate_json_report(db: Session, incident_id: str) -> Dict[str, Any]:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found.")

        video = VideoRepository.get_by_id(db, incident.video_id)
        scenarios = CounterfactualRepository.get_by_incident(db, incident_id)
        reviews = ReviewRepository.get_by_incident(db, incident_id)

        return {
            "incident_id": incident.id,
            "video_id": incident.video_id,
            "video_filename": video.original_filename if video else None,
            "frame_index": incident.frame_index,
            "timestamp_sec": incident.timestamp_sec,
            "incident_type": incident.incident_type,
            "ai_assessment": incident.ai_assessment,
            "margin_meters": incident.margin_meters,
            "status": incident.status,
            "evidence_metadata": incident.evidence_metadata,
            "uncertainty_metadata": incident.uncertainty_metadata,
            "model_version": incident.model_version,
            "counterfactual_scenarios": [
                {
                    "name": s.scenario_name,
                    "frame_offset": s.frame_offset,
                    "timing_offset_ms": s.timing_offset_ms,
                    "position_perturbation_m": s.position_perturbation_m,
                    "computed_margin_m": s.computed_margin_m,
                    "is_offside": s.is_offside,
                    "result_changed": s.result_changed,
                    "rationale": s.rationale
                }
                for s in scenarios
            ],
            "reviews": [
                {
                    "reviewer_name": r.reviewer_name,
                    "verdict": r.reviewer_verdict,
                    "rule": r.rule_reference,
                    "confidence": r.reviewer_confidence,
                    "notes": r.notes,
                    "created_at": r.created_at.isoformat()
                }
                for r in reviews
            ],
            "report_generated_at": datetime.utcnow().isoformat()
        }

    @staticmethod
    def generate_csv_report(db: Session, incident_id: str) -> str:
        incident = IncidentRepository.get_by_id(db, incident_id)
        if not incident:
            raise ValueError(f"Incident {incident_id} not found.")

        scenarios = CounterfactualRepository.get_by_incident(db, incident_id)
        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["Incident_ID", "Scenario_Name", "Frame_Offset", "Timing_Offset_MS", "Position_Perturbation_M", "Computed_Margin_M", "Is_Offside", "Result_Changed", "Rationale"])

        for s in scenarios:
            writer.writerow([
                incident.id,
                s.scenario_name,
                s.frame_offset,
                s.timing_offset_ms,
                s.position_perturbation_m,
                s.computed_margin_m,
                s.is_offside,
                s.result_changed,
                s.rationale
            ])

        return output.getvalue()
