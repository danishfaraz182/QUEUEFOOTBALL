import React from 'react';
import {
  ShieldAlert,
  GitBranch,
  ShieldCheck,
  AlertTriangle,
  Info,
  CheckCircle2,
  Compass,
  Crosshair
} from 'lucide-react';
import { Incident } from '../types';

interface AnalysisPanelProps {
  selectedIncident: Incident | null;
  onOpenCounterfactual: (inc: Incident) => void;
  onOpenAudit: (inc: Incident) => void;
  onReconstructOffside?: () => void;
}

export const AnalysisPanel: React.FC<AnalysisPanelProps> = ({
  selectedIncident,
  onOpenCounterfactual,
  onOpenAudit,
  onReconstructOffside
}) => {
  if (!selectedIncident) {
    return (
      <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-6 flex flex-col items-center justify-center text-center text-[#9AAEA3] h-full shadow-lg">
        <Compass className="w-10 h-10 text-[#263A30] mb-3 animate-pulse" />
        <h4 className="text-sm font-semibold text-[#F2F7F3] mb-1">No Incident Selected</h4>
        <p className="text-xs max-w-xs">
          Select an incident marker from the timeline or seek to an event frame to inspect visual evidence and geometry.
        </p>
      </div>
    );
  }

  const ev = selectedIncident.evidence_metadata || {};
  const unc = selectedIncident.uncertainty_metadata || {};

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'reviewed_by_human':
        return <span className="bg-[#C8FF3D]/15 text-[#C8FF3D] border border-[#C8FF3D]/40 px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1.5"><ShieldCheck className="w-3.5 h-3.5" /> Reviewed by Human</span>;
      case 'potential_issue':
      case 'requires_review':
        return <span className="bg-[#FFB547]/15 text-[#FFB547] border border-[#FFB547]/40 px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1.5"><AlertTriangle className="w-3.5 h-3.5" /> Requires Human Review</span>;
      case 'inconclusive':
        return <span className="bg-[#FF5D63]/15 text-[#FF5D63] border border-[#FF5D63]/40 px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1.5"><AlertTriangle className="w-3.5 h-3.5" /> Inconclusive</span>;
      default:
        return <span className="bg-[#65BFFF]/15 text-[#65BFFF] border border-[#65BFFF]/40 px-2.5 py-1 rounded text-xs font-semibold flex items-center gap-1.5"><CheckCircle2 className="w-3.5 h-3.5" /> Evidence Available</span>;
    }
  };

  const isOffside = selectedIncident.ai_assessment.toLowerCase().includes('offside') && !selectedIncident.ai_assessment.toLowerCase().includes('onside');

  return (
    <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-4 flex flex-col gap-4 shadow-xl text-xs overflow-y-auto max-h-[820px]">
      {/* Header & Status */}
      <div className="flex items-start justify-between border-b border-[#263A30] pb-3">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="uppercase font-mono text-[10px] tracking-wider text-[#9AAEA3] bg-[#0B3D2E] px-2 py-0.5 rounded border border-[#263A30]">
              {selectedIncident.incident_type.toUpperCase()}
            </span>
            <span className="text-[#9AAEA3] font-mono">Frame #{selectedIncident.frame_index} ({selectedIncident.timestamp_sec.toFixed(2)}s)</span>
          </div>
          <h3 className="text-sm font-bold text-[#F2F7F3] leading-snug">{selectedIncident.title}</h3>
        </div>
        <div>{getStatusBadge(selectedIncident.status)}</div>
      </div>

      {/* Primary Finding Alert Box */}
      <div className={`p-3 rounded-lg border flex items-start gap-2.5 ${
        isOffside
          ? 'bg-[#FF5D63]/10 border-[#FF5D63]/40 text-[#F2F7F3]'
          : 'bg-[#C8FF3D]/10 border-[#C8FF3D]/40 text-[#F2F7F3]'
      }`}>
        <ShieldAlert className={`w-4 h-4 shrink-0 mt-0.5 ${isOffside ? 'text-[#FF5D63]' : 'text-[#C8FF3D]'}`} />
        <div>
          <div className="text-xs font-bold flex items-center gap-2">
            <span>Primary AI Finding:</span>
            <span className={isOffside ? 'text-[#FF5D63]' : 'text-[#C8FF3D]'}>{selectedIncident.ai_assessment}</span>
          </div>
          {selectedIncident.margin_meters !== undefined && selectedIncident.margin_meters !== null && (
            <div className="text-[11px] text-[#9AAEA3] mt-0.5 font-mono">
              Geometric Margin: <strong className="text-[#F2F7F3]">{selectedIncident.margin_meters > 0 ? `+${selectedIncident.margin_meters.toFixed(3)}m` : `${selectedIncident.margin_meters.toFixed(3)}m`}</strong> (excluding arms & hands per Law 11).
            </div>
          )}
        </div>
      </div>

      {/* Detailed Technical Metrics Grid */}
      <div className="grid grid-cols-2 gap-2">
        <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
          <span className="text-[10px] text-[#9AAEA3] uppercase block">Positional Uncertainty</span>
          <span className="font-mono font-bold text-[#FFB547] text-sm">
            ±{unc.uncertainty_radius_m ? `${unc.uncertainty_radius_m.toFixed(2)}m` : '0.20m'}
          </span>
          <span className="text-[10px] text-[#9AAEA3] block mt-0.5">Shutter & detector envelope</span>
        </div>

        <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
          <span className="text-[10px] text-[#9AAEA3] uppercase block">Timing Sensitivity</span>
          <span className={`font-mono font-bold text-sm ${
            unc.timing_sensitivity === 'High' ? 'text-[#FF5D63]' : (unc.timing_sensitivity === 'Moderate' ? 'text-[#FFB547]' : 'text-[#C8FF3D]')
          }`}>
            {unc.timing_sensitivity || 'Moderate'}
          </span>
          <span className="text-[10px] text-[#9AAEA3] block mt-0.5">±1 frame variation sensitivity</span>
        </div>

        <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
          <span className="text-[10px] text-[#9AAEA3] uppercase block">Target Attacker</span>
          <span className="font-mono font-bold text-[#C8FF3D] text-sm">
            ID #{ev.attacker_id ?? 'Auto'}
          </span>
          <span className="text-[10px] text-[#9AAEA3] block mt-0.5">Torso/boot proxy point</span>
        </div>

        <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
          <span className="text-[10px] text-[#9AAEA3] uppercase block">2nd-Last Opponent</span>
          <span className="font-mono font-bold text-[#FF5D63] text-sm">
            ID #{ev.second_last_defender_id ?? 'Auto'}
          </span>
          <span className="text-[10px] text-[#9AAEA3] block mt-0.5">Reference offside line anchor</span>
        </div>
      </div>

      {/* Model Confidence & Grounding Notice */}
      <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-[#65BFFF] mb-1">
          <Info className="w-3.5 h-3.5" />
          <span>Evidence Grounding & Calibration</span>
        </div>
        <p className="text-[11px] text-[#9AAEA3] leading-relaxed">
          {unc.confidence_explanation ||
            "Evaluated using 2D metric pitch homography and second-last opponent body point. Hands and arms are excluded in accordance with IFAB Law 11."}
        </p>
        <div className="flex items-center gap-2 mt-2 pt-2 border-t border-[#263A30] text-[10px] text-[#9AAEA3]">
          <span>Pipeline: <strong className="text-[#F2F7F3]">{selectedIncident.model_version}</strong></span>
          <span>•</span>
          <span>Pitch Plane: <strong className="text-[#C8FF3D]">{ev.is_pitch_calibrated ? 'Calibrated' : 'Estimated'}</strong></span>
        </div>
      </div>

      {/* Recorded Limitations */}
      {ev.limitations && ev.limitations.length > 0 && (
        <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30] text-[11px]">
          <span className="text-[#FFB547] font-semibold flex items-center gap-1 mb-1">
            <AlertTriangle className="w-3 h-3" /> Limitations & Assumptions:
          </span>
          <ul className="list-disc list-inside space-y-0.5 text-[#9AAEA3]">
            {ev.limitations.map((limit: string, idx: number) => (
              <li key={idx}>{limit}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Interactive Research Actions */}
      <div className="flex flex-col gap-2 pt-2 border-t border-[#263A30]">
        {onReconstructOffside && (
          <button
            onClick={onReconstructOffside}
            className="w-full py-2 px-3 rounded-lg bg-[#0B3D2E] hover:bg-[#142822] text-[#C8FF3D] border border-[#C8FF3D]/40 font-semibold text-xs flex items-center justify-center gap-2 transition-colors"
          >
            <Crosshair className="w-3.5 h-3.5" />
            <span>Re-verify Offside Line</span>
          </button>
        )}

        <button
          onClick={() => onOpenCounterfactual(selectedIncident)}
          className="w-full py-2 px-3 rounded-lg bg-[#C8FF3D] hover:bg-[#b5eb32] text-[#08110F] font-bold text-xs flex items-center justify-center gap-2 shadow transition-colors"
        >
          <GitBranch className="w-4 h-4" />
          <span>Launch Counterfactual Replay</span>
        </button>

        <button
          onClick={() => onOpenAudit(selectedIncident)}
          className="w-full py-2 px-3 rounded-lg bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] font-semibold text-xs border border-[#263A30] flex items-center justify-center gap-2 transition-colors"
        >
          <ShieldCheck className="w-4 h-4 text-[#C8FF3D]" />
          <span>Record Human Referee Verdict</span>
        </button>
      </div>
    </div>
  );
};
