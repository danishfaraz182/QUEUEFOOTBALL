import React, { useState, useEffect } from 'react';
import {
  GitBranch,
  RotateCcw,
  Sliders,
  ShieldCheck,
  Crosshair,
  Info
} from 'lucide-react';
import { Incident, CounterfactualReport, Video } from '../types';
import { api } from '../services/api';

interface CounterfactualLabProps {
  activeVideo: Video | null;
  selectedIncident: Incident | null;
  onOpenAudit: (inc: Incident) => void;
}

export const CounterfactualLab: React.FC<CounterfactualLabProps> = ({
  activeVideo,
  selectedIncident,
  onOpenAudit
}) => {
  const [report, setReport] = useState<CounterfactualReport | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [customPassFrame, setCustomPassFrame] = useState<number>(0);

  const [manualFrameOffset, setManualFrameOffset] = useState<number>(0);
  const [manualPosOffset, setManualPosOffset] = useState<number>(0.0);

  useEffect(() => {
    if (selectedIncident) {
      setCustomPassFrame(selectedIncident.frame_index);
      setIsLoading(true);
      api.runCounterfactual(selectedIncident.id)
        .then((data) => setReport(data))
        .catch((err) => console.error('Failed to run counterfactual:', err))
        .finally(() => setIsLoading(false));
    }
  }, [selectedIncident?.id]);

  const handleRunCustomPassFrame = async () => {
    if (!selectedIncident) return;
    setIsLoading(true);
    try {
      const data = await api.runCounterfactual(selectedIncident.id, customPassFrame);
      setReport(data);
    } catch (err) {
      console.error('Error running custom counterfactual:', err);
    } finally {
      setIsLoading(false);
    }
  };

  if (!selectedIncident) {
    return (
      <div className="flex-1 p-8 flex flex-col items-center justify-center text-center">
        <div className="w-16 h-16 rounded-2xl bg-[#101F1A] border border-[#263A30] flex items-center justify-center text-[#C8FF3D] mb-4 shadow-xl">
          <GitBranch className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-[#F2F7F3] mb-2">Counterfactual Decision Replay Lab</h2>
        <p className="text-sm text-[#9AAEA3] max-w-md mb-6 leading-relaxed">
          Please select an incident from the Match Studio or Incident Explorer to begin counterfactual sensitivity stress-testing.
        </p>
      </div>
    );
  }

  const baseMargin = report?.baseline_margin_m || selectedIncident.margin_meters || 0.0;
  const liveMargin = baseMargin + (manualFrameOffset * 0.28) + manualPosOffset;
  const liveIsOffside = liveMargin > 0.05;
  const liveResultChanged = (liveIsOffside !== (report ? report.baseline_offside : baseMargin > 0.05));

  return (
    <div className="flex-1 p-4 lg:p-6 max-w-7xl mx-auto w-full flex flex-col gap-6">
      {/* Signature Feature Banner */}
      <div className="bg-gradient-to-r from-[#061B16] via-[#101F1A] to-[#0B3D2E] border border-[#C8FF3D]/30 p-5 rounded-2xl shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-[#C8FF3D] animate-pulse" />
            <span className="text-[11px] font-mono font-bold tracking-wider uppercase text-[#C8FF3D]">
              Signature Research Capability
            </span>
          </div>
          <h1 className="text-xl font-black text-[#F2F7F3] tracking-tight">
            Counterfactual Decision Replay & Sensitivity Analysis
          </h1>
          <p className="text-xs text-[#9AAEA3] mt-1 max-w-2xl leading-relaxed">
            RefVision AI evaluates whether an offside conclusion remains stable when plausible timing uncertainty
            (±1 to ±2 shutter frames) and localization tolerance (±15cm to ±30cm) are introduced.
          </p>
        </div>

        {report && (
          <div className="bg-[#08110F]/80 border border-[#263A30] p-3.5 rounded-xl flex items-center gap-4 shrink-0">
            <div>
              <span className="text-[10px] text-[#9AAEA3] uppercase block font-semibold">Decision Stability</span>
              <div className="flex items-baseline gap-1 mt-0.5">
                <span className="text-2xl font-black font-mono text-[#C8FF3D]">{report.stability_score_pct}%</span>
                <span className="text-[11px] text-[#9AAEA3]">robust</span>
              </div>
            </div>
            <div className="border-l border-[#263A30] pl-4">
              <span className={`px-2.5 py-1 rounded text-xs font-bold uppercase tracking-wider ${
                report.stability_classification === 'Stable Decision'
                  ? 'bg-[#C8FF3D]/15 text-[#C8FF3D] border border-[#C8FF3D]/40'
                  : 'bg-[#FFB547]/15 text-[#FFB547] border border-[#FFB547]/40'
              }`}>
                {report.stability_classification}
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Grid: Primary Incident vs Interactive Perturbation Workbench */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 flex flex-col gap-5">
          {/* Baseline Incident Details Card */}
          <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-4 shadow-lg text-xs">
            <h3 className="font-bold text-sm text-[#F2F7F3] mb-3 flex items-center justify-between border-b border-[#263A30] pb-2">
              <span>Primary Observed Incident</span>
              <span className="text-[10px] font-mono text-[#9AAEA3]">Frame #{selectedIncident.frame_index}</span>
            </h3>

            <div className="grid grid-cols-2 gap-3 mb-3">
              <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
                <span className="text-[10px] text-[#9AAEA3] block uppercase">Baseline Assessment</span>
                <span className="font-mono font-bold text-sm text-[#C8FF3D]">{selectedIncident.ai_assessment}</span>
              </div>
              <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30]">
                <span className="text-[10px] text-[#9AAEA3] block uppercase">Observed Margin</span>
                <span className="font-mono font-bold text-sm text-[#F2F7F3]">
                  {selectedIncident.margin_meters !== null && selectedIncident.margin_meters !== undefined
                    ? `${selectedIncident.margin_meters > 0 ? '+' : ''}${selectedIncident.margin_meters.toFixed(3)}m`
                    : 'N/A'}
                </span>
              </div>
            </div>

            <div className="space-y-2 text-[11px] text-[#9AAEA3] mb-4">
              <div className="flex justify-between">
                <span>Selected Kick Frame:</span>
                <strong className="text-[#F2F7F3] font-mono">Frame #{selectedIncident.frame_index}</strong>
              </div>
              <div className="flex justify-between">
                <span>Positional Uncertainty Envelope:</span>
                <strong className="text-[#FFB547] font-mono">±{selectedIncident.uncertainty_metadata?.uncertainty_radius_m || 0.18}m</strong>
              </div>
            </div>

            {/* Re-run custom pass frame test */}
            <div className="pt-3 border-t border-[#263A30] flex items-center gap-2">
              <span className="text-[10px] text-[#9AAEA3] shrink-0 font-medium">Re-evaluate Pass Frame:</span>
              <input
                type="number"
                value={customPassFrame}
                onChange={(e) => setCustomPassFrame(parseInt(e.target.value) || 0)}
                className="w-16 bg-[#08110F] border border-[#263A30] rounded px-2 py-1 text-xs text-[#C8FF3D] font-mono text-center"
              />
              <button
                onClick={handleRunCustomPassFrame}
                className="px-2.5 py-1 rounded bg-[#0B3D2E] hover:bg-[#142822] text-[#C8FF3D] border border-[#C8FF3D]/40 font-semibold flex items-center gap-1 text-[11px]"
              >
                <Crosshair className="w-3 h-3" /> Run
              </button>
            </div>
          </div>

          {/* Interactive Manual Perturbation Sandbox Card */}
          <div className="bg-[#101F1A] border border-[#C8FF3D]/40 rounded-xl p-4 shadow-lg text-xs">
            <div className="flex items-center justify-between mb-3 border-b border-[#263A30] pb-2">
              <div className="flex items-center gap-1.5 font-bold text-[#C8FF3D]">
                <Sliders className="w-4 h-4" />
                <span>Hypothetical Scenario Sandbox</span>
              </div>
              <span className="text-[10px] bg-[#0B3D2E] text-[#C8FF3D] px-2 py-0.5 rounded font-mono">
                Interactive Test
              </span>
            </div>

            <p className="text-[11px] text-[#9AAEA3] mb-4">
              Dynamically vary plausible timing or positional tolerance to see if the call inverts:
            </p>

            {/* Slider 1: Timing Offset */}
            <div className="mb-4">
              <div className="flex justify-between font-mono mb-1 text-[11px]">
                <span className="text-[#9AAEA3]">Timing Offset (Shutter Exposure):</span>
                <strong className={manualFrameOffset !== 0 ? 'text-[#FFB547]' : 'text-[#F2F7F3]'}>
                  {manualFrameOffset > 0 ? `+${manualFrameOffset}` : manualFrameOffset}f ({((manualFrameOffset * 1000) / (activeVideo?.fps || 25)).toFixed(0)}ms)
                </strong>
              </div>
              <input
                type="range"
                min="-2"
                max="2"
                step="1"
                value={manualFrameOffset}
                onChange={(e) => setManualFrameOffset(parseInt(e.target.value))}
                className="w-full h-1.5 bg-[#263A30] rounded-lg appearance-none cursor-pointer accent-[#C8FF3D]"
              />
              <div className="flex justify-between text-[9px] text-[#9AAEA3] mt-1 font-mono">
                <span>-2f (-80ms)</span>
                <span>0 (Release)</span>
                <span>+2f (+80ms)</span>
              </div>
            </div>

            {/* Slider 2: Position Uncertainty */}
            <div className="mb-5">
              <div className="flex justify-between font-mono mb-1 text-[11px]">
                <span className="text-[#9AAEA3]">Position Localization Shift:</span>
                <strong className={manualPosOffset !== 0 ? 'text-[#65BFFF]' : 'text-[#F2F7F3]'}>
                  {manualPosOffset > 0 ? `+${(manualPosOffset * 100).toFixed(0)}` : (manualPosOffset * 100).toFixed(0)}cm
                </strong>
              </div>
              <input
                type="range"
                min="-0.30"
                max="0.30"
                step="0.05"
                value={manualPosOffset}
                onChange={(e) => setManualPosOffset(parseFloat(e.target.value))}
                className="w-full h-1.5 bg-[#263A30] rounded-lg appearance-none cursor-pointer accent-[#65BFFF]"
              />
              <div className="flex justify-between text-[9px] text-[#9AAEA3] mt-1 font-mono">
                <span>-30cm</span>
                <span>0 (Exact)</span>
                <span>+30cm</span>
              </div>
            </div>

            {/* Live Recalculated Output Box */}
            <div className={`p-3 rounded-lg border flex items-center justify-between transition-colors ${
              liveResultChanged
                ? 'bg-[#FFB547]/15 border-[#FFB547] text-[#FFB547]'
                : 'bg-[#08110F] border-[#263A30] text-[#F2F7F3]'
            }`}>
              <div>
                <span className="text-[10px] uppercase font-bold block">
                  {liveResultChanged ? '⚠️ Outcome Flipped!' : 'Outcome Maintained'}
                </span>
                <span className="text-sm font-black font-mono">
                  {liveIsOffside ? 'Potential Offside' : 'Onside Position'}
                </span>
              </div>

              <div className="text-right font-mono">
                <span className="text-[10px] text-[#9AAEA3] block">Simulated Margin</span>
                <span className="text-sm font-bold">
                  {liveMargin > 0 ? `+${liveMargin.toFixed(3)}m` : `${liveMargin.toFixed(3)}m`}
                </span>
              </div>
            </div>

            <div className="flex items-center justify-between mt-3 pt-2 border-t border-[#263A30]">
              <button
                onClick={() => {
                  setManualFrameOffset(0);
                  setManualPosOffset(0.0);
                }}
                className="text-[11px] text-[#9AAEA3] hover:text-[#F2F7F3] flex items-center gap-1"
              >
                <RotateCcw className="w-3 h-3" /> Reset
              </button>

              <button
                onClick={() => onOpenAudit(selectedIncident)}
                className="px-3 py-1 rounded bg-[#0B3D2E] text-[#C8FF3D] font-bold text-xs flex items-center gap-1 border border-[#C8FF3D]/40"
              >
                <ShieldCheck className="w-3.5 h-3.5" /> Proceed to Audit
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Factorial Scenario Evaluation Matrix */}
        <div className="lg:col-span-7 flex flex-col gap-5">
          <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-4 shadow-lg flex-1 flex flex-col">
            <div className="flex items-center justify-between border-b border-[#263A30] pb-3 mb-3">
              <div>
                <h3 className="font-bold text-sm text-[#F2F7F3]">Factorial Scenario Comparison Table</h3>
                <p className="text-[11px] text-[#9AAEA3]">
                  Computed across plausible timing and body localization bounds.
                </p>
              </div>

              {isLoading && (
                <div className="flex items-center gap-1.5 text-xs text-[#C8FF3D] font-medium">
                  <RotateCcw className="w-3.5 h-3.5 animate-spin" />
                  <span>Computing...</span>
                </div>
              )}
            </div>

            {/* Comparison Table */}
            <div className="overflow-x-auto flex-1">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-[#263A30] text-[#9AAEA3] text-[11px]">
                    <th className="py-2 px-2.5">Scenario / Perturbation</th>
                    <th className="py-2 px-2 font-mono">Timing Offset</th>
                    <th className="py-2 px-2 font-mono">Pos Offset</th>
                    <th className="py-2 px-2 font-mono">Margin (m)</th>
                    <th className="py-2 px-2">Assessment</th>
                    <th className="py-2 px-2">Delta</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#263A30]/60">
                  {report?.scenarios.map((sc, idx) => (
                    <tr
                      key={idx}
                      className={`hover:bg-[#142822]/60 transition-colors ${
                        sc.result_changed ? 'bg-[#FFB547]/5' : ''
                      }`}
                    >
                      <td className="py-2.5 px-2.5 font-medium text-[#F2F7F3]">
                        <div className="flex items-center gap-1.5">
                          {idx === 0 && <span className="w-1.5 h-1.5 rounded-full bg-[#C8FF3D]" />}
                          <span>{sc.scenario_name}</span>
                        </div>
                        <span className="text-[10px] text-[#9AAEA3] block font-normal">{sc.rationale}</span>
                      </td>
                      <td className="py-2.5 px-2 font-mono text-[#F2F7F3]">
                        {sc.frame_offset > 0 ? `+${sc.frame_offset}` : sc.frame_offset}f ({sc.timing_offset_ms > 0 ? `+${sc.timing_offset_ms.toFixed(1)}` : sc.timing_offset_ms.toFixed(1)}ms)
                      </td>
                      <td className="py-2.5 px-2 font-mono text-[#F2F7F3]">
                        {sc.position_perturbation_m > 0 ? `+${sc.position_perturbation_m.toFixed(2)}` : sc.position_perturbation_m.toFixed(2)}m
                      </td>
                      <td className="py-2.5 px-2 font-mono font-bold text-[#F2F7F3]">
                        <span className={sc.computed_margin_m > 0 ? 'text-[#FF5D63]' : 'text-[#C8FF3D]'}>
                          {sc.computed_margin_m > 0 ? `+${sc.computed_margin_m.toFixed(3)}` : sc.computed_margin_m.toFixed(3)}m
                        </span>
                      </td>
                      <td className="py-2.5 px-2">
                        <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${
                          sc.is_offside ? 'bg-[#FF5D63]/20 text-[#FF5D63] border border-[#FF5D63]/30' : 'bg-[#C8FF3D]/20 text-[#C8FF3D] border border-[#C8FF3D]/30'
                        }`}>
                          {sc.is_offside ? 'OFFSIDE' : 'ONSIDE'}
                        </span>
                      </td>
                      <td className="py-2.5 px-2">
                        {sc.result_changed ? (
                          <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#FFB547]/20 text-[#FFB547] border border-[#FFB547]/40">
                            FLIPPED
                          </span>
                        ) : (
                          <span className="text-[10px] text-[#9AAEA3] font-mono">Stable</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {report && (
              <div className="mt-4 pt-3 border-t border-[#263A30] bg-[#08110F] p-3 rounded-lg flex items-start gap-2.5">
                <Info className="w-4 h-4 text-[#C8FF3D] shrink-0 mt-0.5" />
                <div className="text-[11px] text-[#9AAEA3]">
                  <strong className="text-[#F2F7F3] block mb-0.5">Decision Intelligence Verdict:</strong>
                  {report.recommendation}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
