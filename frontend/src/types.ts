export interface Video {
  id: string;
  original_filename: string;
  stored_filename: string;
  duration_sec: number;
  fps: number;
  frame_count: number;
  width: number;
  height: number;
  processing_status: 'uploaded' | 'processing' | 'completed' | 'failed';
  progress_pct: number;
  error_message?: string | null;
  calibration_data?: {
    points: Array<{ image_x: number; image_y: number; pitch_x: number; pitch_y: number; name: string }>;
    pitch_length: number;
    pitch_width: number;
  } | null;
  created_at: string;
  updated_at: string;
}

export interface BoundingBox {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  confidence: number;
  class_id: number;
  class_name: string;
  track_id?: number | null;
  team?: 'attacking' | 'defending' | 'goalkeeper' | 'referee' | 'unknown' | null;
  color_rgb?: [number, number, number] | null;
}

export interface FrameDetections {
  frame_index: number;
  timestamp_sec: number;
  players: BoundingBox[];
  ball?: BoundingBox | null;
  referees?: BoundingBox[];
}

export interface Incident {
  id: string;
  video_id: string;
  timestamp_sec: number;
  frame_index: number;
  incident_type: 'offside' | 'ball_touch' | 'foul_challenge';
  title: string;
  description: string;
  ai_assessment: string;
  margin_meters?: number | null;
  status: 'detected' | 'processing' | 'evidence_available' | 'potential_issue' | 'inconclusive' | 'requires_review' | 'reviewed_by_human';
  evidence_metadata: {
    attacker_id?: number;
    second_last_defender_id?: number;
    attacker_point?: [number, number];
    defender_point?: [number, number];
    attacker_pitch_coords?: [number, number];
    defender_pitch_coords?: [number, number];
    offside_line_start?: [number, number];
    offside_line_end?: [number, number];
    is_pitch_calibrated?: boolean;
    limitations?: string[];
    law_reference?: string;
    closest_player_id?: number;
    distance_to_player_px?: number;
    direction_deflection_deg?: number;
    velocity_change?: number;
    evidence_quality?: string;
  };
  uncertainty_metadata: {
    uncertainty_radius_m?: number;
    timing_sensitivity?: 'Low' | 'Moderate' | 'High';
    position_sensitivity?: 'Low' | 'Moderate' | 'High';
    stability_score_pct?: number;
    stability_classification?: string;
    confidence_explanation?: string;
    recommendation?: string;
  };
  model_version: string;
  preview_frame_path?: string | null;
  created_at: string;
  video_filename?: string | null;
}

export interface ScenarioItem {
  id?: string;
  scenario_name: string;
  frame_index: number;
  frame_offset: number;
  timing_offset_ms: number;
  position_perturbation_m: number;
  computed_margin_m: number;
  is_offside: boolean;
  result_changed: boolean;
  is_hypothetical: boolean;
  rationale: string;
}

export interface CounterfactualReport {
  incident_id: string;
  baseline_frame: number;
  baseline_margin_m: number;
  baseline_offside: boolean;
  total_scenarios_evaluated: number;
  flip_scenarios_count: number;
  stability_score_pct: number;
  stability_classification: 'Stable Decision' | 'Sensitive to Uncertainty' | 'Highly Volatile' | 'Stability not established';
  timing_sensitivity: 'Low' | 'Moderate' | 'High';
  position_sensitivity: 'Low' | 'Moderate' | 'High';
  recommendation: string;
  scenarios: ScenarioItem[];
}

export interface Review {
  id: string;
  incident_id: string;
  reviewer_name: string;
  reviewer_verdict: 'Correct' | 'Incorrect' | 'Inconclusive' | 'More footage required';
  rule_reference: string;
  reviewer_confidence: 'High' | 'Medium' | 'Low';
  alternative_interpretation?: string | null;
  notes: string;
  created_at: string;
}

export interface MetricSummary {
  precision: number;
  recall: number;
  f1_score: number;
  total_samples: number;
  true_positives: number;
  false_positives: number;
  false_negatives: number;
  true_negatives: number;
  inconclusive_count: number;
}

export interface EvaluationSummary {
  dataset_name: string;
  model_version: string;
  evaluation_date: string;
  player_detection: MetricSummary;
  ball_detection: MetricSummary;
  offside_classification: MetricSummary;
  timing_error_ms: number;
  counterfactual_stability_pct: number;
  inconclusive_rate_pct: number;
  performance_by_angle: Record<string, { accuracy_pct: number; samples: number }>;
  confusion_matrix: number[][];
  notes: string[];
}
