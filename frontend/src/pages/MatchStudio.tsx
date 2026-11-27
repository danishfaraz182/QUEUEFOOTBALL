import React, { useState, useEffect } from 'react';
import { VideoPlayer } from '../components/VideoPlayer';
import { AnalysisPanel } from '../components/AnalysisPanel';
import { PitchRadar } from '../components/PitchRadar';
import { CalibrationModal } from '../components/CalibrationModal';
import { Video, Incident, FrameDetections } from '../types';
import { api } from '../services/api';
import { Sliders, RefreshCw, FileVideo, Crosshair } from 'lucide-react';

interface MatchStudioProps {
  activeVideo: Video | null;
  setActiveVideo: (v: Video | null) => void;
  incidents: Incident[];
  setIncidents?: React.Dispatch<React.SetStateAction<Incident[]>>;
  selectedIncident: Incident | null;
  setSelectedIncident: (inc: Incident | null) => void;
  onOpenCounterfactual: (inc: Incident) => void;
  onOpenAudit: (inc: Incident) => void;
}

export const MatchStudio: React.FC<MatchStudioProps> = ({
  activeVideo,
  setActiveVideo,
  incidents,
  selectedIncident,
  setSelectedIncident,
  onOpenCounterfactual,
  onOpenAudit
}) => {
  const [currentFrame, setCurrentFrame] = useState(0);
  const [activePassFrame, setActivePassFrame] = useState<number | null>(null);
  const [isCalibrating, setIsCalibrating] = useState(false);
  const [detections, setDetections] = useState<FrameDetections | null>(null);
  const [isReconstructing, setIsReconstructing] = useState(false);

  useEffect(() => {
    if (selectedIncident) {
      setCurrentFrame(selectedIncident.frame_index);
      setActivePassFrame(selectedIncident.frame_index);
    }
  }, [selectedIncident]);

  useEffect(() => {
    if (activeVideo) {
      api.getFrameDetections(activeVideo.id, currentFrame)
        .then((data) => setDetections(data))
        .catch(() => setDetections(null));
    }
  }, [activeVideo, currentFrame]);

  const handleReconstructAtCurrentFrame = async () => {
    if (!activeVideo) return;
    setIsReconstructing(true);
    try {
      const res = await api.reconstructOffside(activeVideo.id, {
        frame_index: currentFrame,
        pass_frame_index: activePassFrame ?? currentFrame,
      });

      const tempInc: Incident = {
        id: selectedIncident?.id || 'temp_rec',
        video_id: activeVideo.id,
        timestamp_sec: res.timestamp_sec,
        frame_index: res.frame_index,
        incident_type: 'offside',
        title: `Dynamic Offside Check (Frame #${res.frame_index})`,
        description: `Manual pass frame #${res.pass_frame_selected} evaluated against second-last defender.`,
        ai_assessment: res.primary_assessment,
        margin_meters: res.margin_meters,
        status: res.margin_meters && Math.abs(res.margin_meters) < 0.35 ? 'requires_review' : 'evidence_available',
        evidence_metadata: {
          attacker_id: res.attacker_id,
          second_last_defender_id: res.second_last_defender_id,
          attacker_point: res.attacker_point,
          defender_point: res.defender_point,
          attacker_pitch_coords: res.attacker_pitch_coords,
          defender_pitch_coords: res.defender_pitch_coords,
          offside_line_start: res.offside_line_start,
          offside_line_end: res.offside_line_end,
          is_pitch_calibrated: res.is_pitch_calibrated,
          limitations: res.limitations,
          law_reference: 'IFAB Law 11 - Offside Position Reconstructed'
        },
        uncertainty_metadata: {
          uncertainty_radius_m: res.uncertainty_radius_m,
          timing_sensitivity: res.timing_sensitivity,
          position_sensitivity: res.position_sensitivity,
          confidence_explanation: 'Dynamically computed line using calibrated pitch homography.'
        },
        model_version: 'RefVision-Dynamic-v1.0',
        created_at: new Date().toISOString()
      };
      setSelectedIncident(tempInc);
    } catch (err) {
      console.error('Error reconstructing offside:', err);
    } finally {
      setIsReconstructing(false);
    }
  };

  if (!activeVideo) {
    return (
      <div className="flex-1 p-8 flex flex-col items-center justify-center text-center">
        <div className="w-16 h-16 rounded-2xl bg-[#101F1A] border border-[#263A30] flex items-center justify-center text-[#C8FF3D] mb-4 shadow-xl">
          <FileVideo className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-[#F2F7F3] mb-2">Welcome to RefVision Match Studio</h2>
        <p className="text-sm text-[#9AAEA3] max-w-md mb-6 leading-relaxed">
          Select or upload a football match video to begin frame-accurate decision analysis, 
          offside line reconstruction, and counterfactual decision stability testing.
        </p>
      </div>
    );
  }

  return (
    <div className="flex-1 p-4 lg:p-6 flex flex-col gap-5 max-w-[1720px] mx-auto w-full">
      {/* Studio Header & Tooling Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-[#101F1A] border border-[#263A30] p-3 rounded-xl shadow-md">
        <div className="flex items-center gap-3">
          <div className="w-3 h-3 rounded-full bg-[#C8FF3D]" />
          <div>
            <h2 className="text-sm font-bold text-[#F2F7F3] flex items-center gap-2">
              <span>{activeVideo.original_filename}</span>
              <span className="text-[11px] font-mono text-[#9AAEA3]">
                ({activeVideo.frame_count} frames @ {activeVideo.fps.toFixed(1)} fps)
              </span>
            </h2>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleReconstructAtCurrentFrame}
            disabled={isReconstructing}
            className="px-3 py-1.5 rounded-lg bg-[#0B3D2E] hover:bg-[#142822] text-[#C8FF3D] border border-[#C8FF3D]/40 text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-sm"
          >
            {isReconstructing ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Crosshair className="w-3.5 h-3.5" />}
            <span>Reconstruct Line (Frame #{currentFrame})</span>
          </button>

          <button
            onClick={() => setIsCalibrating(true)}
            className="px-3 py-1.5 rounded-lg bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] text-xs font-medium flex items-center gap-1.5 transition-colors"
          >
            <Sliders className="w-3.5 h-3.5 text-[#65BFFF]" />
            <span>Pitch Calibration</span>
          </button>
        </div>
      </div>

      {/* Main Grid: Video Player + Analytical HUD */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-8 flex flex-col gap-4">
          <VideoPlayer
            video={activeVideo}
            currentFrame={currentFrame}
            setCurrentFrame={setCurrentFrame}
            incidents={incidents}
            onSelectIncident={setSelectedIncident}
            selectedIncident={selectedIncident}
            activePassFrame={activePassFrame}
            onSetPassFrame={(f) => {
              setActivePassFrame(f);
              handleReconstructAtCurrentFrame();
            }}
          />

          {incidents.length > 0 && (
            <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
              <span className="text-[#9AAEA3] text-[11px] uppercase font-bold shrink-0">Clip Incidents:</span>
              {incidents.map((inc) => {
                const isSelected = selectedIncident?.id === inc.id;
                return (
                  <button
                    key={inc.id}
                    onClick={() => {
                      setSelectedIncident(inc);
                      setCurrentFrame(inc.frame_index);
                    }}
                    className={`px-3 py-1 rounded-lg border text-xs font-medium shrink-0 flex items-center gap-2 transition-all ${
                      isSelected
                        ? 'bg-[#0B3D2E] text-[#C8FF3D] border-[#C8FF3D]/50 shadow-sm'
                        : 'bg-[#101F1A] text-[#9AAEA3] hover:text-[#F2F7F3] border-[#263A30]'
                    }`}
                  >
                    <span className={`w-2 h-2 rounded-full ${inc.incident_type === 'offside' ? 'bg-[#FF5D63]' : 'bg-[#FFB547]'}`} />
                    <span>{inc.title}</span>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        <div className="lg:col-span-4 flex flex-col gap-4">
          <AnalysisPanel
            selectedIncident={selectedIncident}
            onOpenCounterfactual={onOpenCounterfactual}
            onOpenAudit={onOpenAudit}
            onReconstructOffside={handleReconstructAtCurrentFrame}
          />

          <PitchRadar
            detections={detections}
            selectedIncident={selectedIncident}
            pitchLength={activeVideo.calibration_data?.pitch_length || 105.0}
            pitchWidth={activeVideo.calibration_data?.pitch_width || 68.0}
          />
        </div>
      </div>

      <CalibrationModal
        video={activeVideo}
        isOpen={isCalibrating}
        onClose={() => setIsCalibrating(false)}
        onCalibrationSaved={(updated) => setActiveVideo(updated)}
      />
    </div>
  );
};
