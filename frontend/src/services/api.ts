import {
  Video,
  Incident,
  FrameDetections,
  CounterfactualReport,
  Review,
  EvaluationSummary,
  ScenarioItem
} from '../types';

const BASE_URL = '/api';

export const api = {
  // Health
  async getHealth() {
    const res = await fetch(`${BASE_URL}/health`);
    if (!res.ok) throw new Error('Failed to fetch system health');
    return res.json();
  },

  // Videos
  async getVideos(): Promise<Video[]> {
    const res = await fetch(`${BASE_URL}/videos`);
    if (!res.ok) throw new Error('Failed to fetch videos');
    return res.json();
  },

  async getVideo(id: string): Promise<Video> {
    const res = await fetch(`${BASE_URL}/videos/${id}`);
    if (!res.ok) throw new Error('Failed to fetch video details');
    return res.json();
  },

  async getVideoStatus(id: string): Promise<{ processing_status: string; progress_pct: number }> {
    const res = await fetch(`${BASE_URL}/videos/${id}/status`);
    if (!res.ok) throw new Error('Failed to fetch video status');
    return res.json();
  },

  async uploadVideo(file: File, autoAnalyze: boolean = true): Promise<Video> {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${BASE_URL}/videos/upload?auto_analyze=${autoAnalyze}`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(err.detail || 'Upload failed');
    }
    return res.json();
  },

  async loadDemoVideo(): Promise<Video> {
    const res = await fetch(`${BASE_URL}/videos/load-demo`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to load demo video');
    return res.json();
  },

  async calibratePitch(
    videoId: string,
    points: Array<{ image_x: number; image_y: number; pitch_x: number; pitch_y: number; name: string }>
  ): Promise<Video> {
    const res = await fetch(`${BASE_URL}/videos/${videoId}/calibrate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ points, pitch_length: 105.0, pitch_width: 68.0 }),
    });
    if (!res.ok) throw new Error('Failed to calibrate pitch');
    return res.json();
  },

  getVideoStreamUrl(id: string): string {
    return `${BASE_URL}/videos/${id}/stream`;
  },

  getFrameImageUrl(videoId: string, frameIdx: number): string {
    return `${BASE_URL}/videos/${videoId}/frames/${frameIdx}`;
  },

  // Analysis & Detections
  async triggerAnalysis(videoId: string): Promise<any> {
    const res = await fetch(`${BASE_URL}/videos/${videoId}/analyze`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to trigger analysis');
    return res.json();
  },

  async getFrameDetections(videoId: string, frameIdx: number): Promise<FrameDetections> {
    const res = await fetch(`${BASE_URL}/videos/${videoId}/frame-detections/${frameIdx}`);
    if (!res.ok) throw new Error('Failed to fetch frame detections');
    return res.json();
  },

  async reconstructOffside(videoId: string, req: { frame_index: number; pass_frame_index?: number; attacking_player_id?: number }): Promise<any> {
    const res = await fetch(`${BASE_URL}/videos/${videoId}/offside-reconstruct`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(req),
    });
    if (!res.ok) throw new Error('Failed to reconstruct offside');
    return res.json();
  },

  // Incidents
  async getIncidents(params?: { incident_type?: string; status?: string; search?: string }): Promise<Incident[]> {
    const query = new URLSearchParams();
    if (params?.incident_type) query.append('incident_type', params.incident_type);
    if (params?.status) query.append('status', params.status);
    if (params?.search) query.append('search', params.search);

    const res = await fetch(`${BASE_URL}/incidents?${query.toString()}`);
    if (!res.ok) throw new Error('Failed to fetch incidents');
    return res.json();
  },

  async getVideoIncidents(videoId: string): Promise<Incident[]> {
    const res = await fetch(`${BASE_URL}/incidents/video/${videoId}`);
    if (!res.ok) throw new Error('Failed to fetch video incidents');
    return res.json();
  },

  async getIncident(id: string): Promise<Incident> {
    const res = await fetch(`${BASE_URL}/incidents/${id}`);
    if (!res.ok) throw new Error('Failed to fetch incident details');
    return res.json();
  },

  getIncidentReportUrl(incidentId: string, format: 'html' | 'json' | 'csv' = 'html'): string {
    return `${BASE_URL}/incidents/${incidentId}/report?format=${format}`;
  },

  // Counterfactual
  async runCounterfactual(incidentId: string, customPassFrame?: number): Promise<CounterfactualReport> {
    const res = await fetch(`${BASE_URL}/incidents/${incidentId}/counterfactual`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ incident_id: incidentId, custom_pass_frame: customPassFrame }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Counterfactual analysis failed' }));
      throw new Error(err.detail || 'Counterfactual analysis failed');
    }
    return res.json();
  },

  async getScenarios(incidentId: string): Promise<ScenarioItem[]> {
    const res = await fetch(`${BASE_URL}/incidents/${incidentId}/scenarios`);
    if (!res.ok) throw new Error('Failed to fetch scenarios');
    return res.json();
  },

  // Reviews
  async submitReview(incidentId: string, review: {
    reviewer_name: string;
    reviewer_verdict: string;
    rule_reference: string;
    reviewer_confidence: string;
    notes: string;
    alternative_interpretation?: string;
  }): Promise<Review> {
    const res = await fetch(`${BASE_URL}/incidents/${incidentId}/review`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ incident_id: incidentId, ...review }),
    });
    if (!res.ok) throw new Error('Failed to submit review');
    return res.json();
  },

  async getReviews(incidentId: string): Promise<Review[]> {
    const res = await fetch(`${BASE_URL}/incidents/${incidentId}/reviews`);
    if (!res.ok) throw new Error('Failed to fetch reviews');
    return res.json();
  },

  // Evaluation
  async getEvaluationSummary(): Promise<EvaluationSummary> {
    const res = await fetch(`${BASE_URL}/evaluation/summary`);
    if (!res.ok) throw new Error('Failed to fetch evaluation summary');
    return res.json();
  },
};
