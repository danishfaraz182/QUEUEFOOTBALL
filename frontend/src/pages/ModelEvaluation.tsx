import React, { useState, useEffect } from 'react';
import {
  Download,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Zap,
  Info,
  Layers,
  Camera,
  RefreshCw
} from 'lucide-react';
import { EvaluationSummary } from '../types';
import { api } from '../services/api';

export const ModelEvaluation: React.FC = () => {
  const [evalData, setEvalData] = useState<EvaluationSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.getEvaluationSummary()
      .then((data) => setEvalData(data))
      .catch((err) => console.error('Failed to load evaluation summary:', err))
      .finally(() => setIsLoading(false));
  }, []);

  const downloadJson = () => {
    if (!evalData) return;
    const blob = new Blob([JSON.stringify(evalData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `refvision_evaluation_${evalData.dataset_name}.json`;
    a.click();
  };

  if (isLoading) {
    return (
      <div className="flex-1 p-8 flex flex-col items-center justify-center text-center">
        <RefreshCw className="w-8 h-8 text-[#C8FF3D] animate-spin mb-3" />
        <h3 className="text-sm font-semibold text-[#F2F7F3]">Computing Model Evaluation Metrics...</h3>
        <p className="text-xs text-[#9AAEA3] mt-1">Cross-referencing verified benchmark test clips with ground-truth offside annotations.</p>
      </div>
    );
  }

  if (!evalData) {
    return (
      <div className="flex-1 p-8 text-center text-[#9AAEA3]">
        <AlertCircle className="w-10 h-10 text-[#FFB547] mx-auto mb-2" />
        <h3 className="text-base font-bold text-[#F2F7F3]">No evaluation results available</h3>
        <p className="text-xs mt-1">Evaluation dataset has not been processed yet.</p>
      </div>
    );
  }

  const off = evalData.offside_classification;
  const pl = evalData.player_detection;
  const ball = evalData.ball_detection;

  return (
    <div className="flex-1 p-4 lg:p-6 max-w-7xl mx-auto w-full flex flex-col gap-6 text-xs">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#263A30] pb-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[10px] font-mono uppercase bg-[#0B3D2E] text-[#C8FF3D] px-2 py-0.5 rounded border border-[#263A30]">
              Empirical Benchmark
            </span>
            <span className="text-[#9AAEA3] font-mono">{evalData.dataset_name}</span>
          </div>
          <h1 className="text-xl font-bold text-[#F2F7F3]">Model Evaluation & Forensic Benchmark</h1>
        </div>

        <button
          onClick={downloadJson}
          className="px-3 py-1.5 rounded-lg bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] text-xs font-semibold flex items-center gap-1.5 transition-colors self-start sm:self-auto"
        >
          <Download className="w-3.5 h-3.5 text-[#C8FF3D]" />
          <span>Download Evaluation JSON</span>
        </button>
      </div>

      {/* Top Level Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-[#101F1A] border border-[#263A30] p-4 rounded-xl shadow">
          <div className="flex items-center justify-between text-[#9AAEA3] mb-1">
            <span className="font-semibold uppercase text-[10px]">Offside F1-Score</span>
            <CheckCircle2 className="w-4 h-4 text-[#C8FF3D]" />
          </div>
          <div className="text-2xl font-black font-mono text-[#C8FF3D]">
            {(off.f1_score * 100).toFixed(1)}%
          </div>
          <div className="flex items-center justify-between text-[11px] text-[#9AAEA3] mt-2 pt-2 border-t border-[#263A30]">
            <span>Prec: {(off.precision * 100).toFixed(0)}%</span>
            <span>Rec: {(off.recall * 100).toFixed(0)}%</span>
          </div>
        </div>

        <div className="bg-[#101F1A] border border-[#263A30] p-4 rounded-xl shadow">
          <div className="flex items-center justify-between text-[#9AAEA3] mb-1">
            <span className="font-semibold uppercase text-[10px]">Counterfactual Stability</span>
            <Zap className="w-4 h-4 text-[#FFB547]" />
          </div>
          <div className="text-2xl font-black font-mono text-[#FFB547]">
            {evalData.counterfactual_stability_pct.toFixed(1)}%
          </div>
          <div className="text-[11px] text-[#9AAEA3] mt-2 pt-2 border-t border-[#263A30]">
            Across ±1 to ±2 shutter frame shifts
          </div>
        </div>

        <div className="bg-[#101F1A] border border-[#263A30] p-4 rounded-xl shadow">
          <div className="flex items-center justify-between text-[#9AAEA3] mb-1">
            <span className="font-semibold uppercase text-[10px]">Mean Timing Error</span>
            <Info className="w-4 h-4 text-[#65BFFF]" />
          </div>
          <div className="text-2xl font-black font-mono text-[#65BFFF]">
            {evalData.timing_error_ms.toFixed(1)}ms
          </div>
          <div className="text-[11px] text-[#9AAEA3] mt-2 pt-2 border-t border-[#263A30]">
            Average pass release delta vs ground truth
          </div>
        </div>

        <div className="bg-[#101F1A] border border-[#263A30] p-4 rounded-xl shadow">
          <div className="flex items-center justify-between text-[#9AAEA3] mb-1">
            <span className="font-semibold uppercase text-[10px]">Inconclusive Rate</span>
            <HelpCircle className="w-4 h-4 text-[#9AAEA3]" />
          </div>
          <div className="text-2xl font-black font-mono text-[#F2F7F3]">
            {evalData.inconclusive_rate_pct.toFixed(1)}%
          </div>
          <div className="text-[11px] text-[#9AAEA3] mt-2 pt-2 border-t border-[#263A30]">
            {off.inconclusive_count} cases flagged for multi-angle VAR
          </div>
        </div>
      </div>

      {/* Grid: Confusion Matrix & Camera Angle Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Confusion Matrix (6 cols) */}
        <div className="lg:col-span-6 bg-[#101F1A] border border-[#263A30] rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-sm text-[#F2F7F3] mb-1">Decision Confusion Matrix (Offside vs Onside)</h3>
            <p className="text-[#9AAEA3] text-[11px] mb-4">
              Evaluated on {off.total_samples} benchmark clips. Verified errors: {off.false_positives} FP, {off.false_negatives} FN.
            </p>

            <div className="grid grid-cols-2 gap-3 max-w-sm mx-auto my-2 text-center">
              <div className="bg-[#08110F] border border-[#263A30] p-4 rounded-lg">
                <span className="text-[10px] text-[#9AAEA3] block uppercase font-mono">True Negative (Onside)</span>
                <span className="text-2xl font-bold font-mono text-[#C8FF3D]">{off.true_negatives}</span>
              </div>
              <div className="bg-[#08110F] border border-[#FF5D63]/40 p-4 rounded-lg">
                <span className="text-[10px] text-[#FF5D63] block uppercase font-mono">False Positive (False Offside)</span>
                <span className="text-2xl font-bold font-mono text-[#FF5D63]">{off.false_positives}</span>
              </div>
              <div className="bg-[#08110F] border border-[#FFB547]/40 p-4 rounded-lg">
                <span className="text-[10px] text-[#FFB547] block uppercase font-mono">False Negative (Missed Offside)</span>
                <span className="text-2xl font-bold font-mono text-[#FFB547]">{off.false_negatives}</span>
              </div>
              <div className="bg-[#08110F] border border-[#263A30] p-4 rounded-lg">
                <span className="text-[10px] text-[#9AAEA3] block uppercase font-mono">True Positive (Offside)</span>
                <span className="text-2xl font-bold font-mono text-[#C8FF3D]">{off.true_positives}</span>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-[#263A30] text-[11px] text-[#9AAEA3]">
            Accuracy: <strong className="text-[#F2F7F3] font-mono">{(((off.true_positives + off.true_negatives) / Math.max(1, off.total_samples - off.inconclusive_count)) * 100).toFixed(1)}%</strong> on conclusive calls.
          </div>
        </div>

        {/* Performance by Camera Angle (6 cols) */}
        <div className="lg:col-span-6 bg-[#101F1A] border border-[#263A30] rounded-xl p-5 shadow-lg flex flex-col justify-between">
          <div>
            <h3 className="font-bold text-sm text-[#F2F7F3] mb-1 flex items-center gap-2">
              <Camera className="w-4 h-4 text-[#65BFFF]" />
              <span>Performance by Broadcast Angle & Perspective</span>
            </h3>
            <p className="text-[#9AAEA3] text-[11px] mb-4">
              Camera height and focal depth significantly influence 2D pitch plane homography stability.
            </p>

            <div className="space-y-3">
              {Object.entries(evalData.performance_by_angle).map(([angleKey, data]) => {
                const angleLabel = angleKey === 'broadcast_tactical' ? 'Tactical Broadcast (Mid-Stands)' : (angleKey === 'high_end_line' ? 'High End-Line (16m Elevation)' : 'Low Broadcast (Ground Level)');
                return (
                  <div key={angleKey} className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="font-semibold text-[#F2F7F3]">{angleLabel}</span>
                      <span className="font-mono text-[#C8FF3D] font-bold">{data.accuracy_pct}%</span>
                    </div>
                    <div className="w-full h-1.5 bg-[#263A30] rounded-full overflow-hidden">
                      <div
                        className="h-full bg-[#C8FF3D] rounded-full"
                        style={{ width: `${data.accuracy_pct}%` }}
                      />
                    </div>
                    <div className="text-[10px] text-[#9AAEA3] mt-1">
                      Tested on {data.samples} ground-truth incidents
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-[#263A30] text-[11px] text-[#9AAEA3]">
            Tactical elevated cameras yield highest stability; low field-level cameras exhibit occlusion.
          </div>
        </div>
      </div>

      {/* Underlying Computer Vision Component Accuracies */}
      <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-5 shadow-lg">
        <h3 className="font-bold text-sm text-[#F2F7F3] mb-3 flex items-center gap-2">
          <Layers className="w-4 h-4 text-[#C8FF3D]" />
          <span>Core Vision Modules Precision & Recall (YOLOv8n + Deep Tracking)</span>
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
            <div className="flex justify-between items-center mb-1">
              <strong className="text-[#F2F7F3]">Player Detection & Tracking</strong>
              <span className="font-mono text-[#C8FF3D] font-bold">{(pl.f1_score * 100).toFixed(1)}% F1</span>
            </div>
            <p className="text-[11px] text-[#9AAEA3] mb-2">Class 0 (person) + Jersey Color Clustering. Tested on 340 player crops.</p>
            <div className="flex justify-between text-[11px] font-mono text-[#9AAEA3]">
              <span>Precision: <strong>{(pl.precision * 100).toFixed(1)}%</strong></span>
              <span>Recall: <strong>{(pl.recall * 100).toFixed(1)}%</strong></span>
              <span>TP: {pl.true_positives}</span>
            </div>
          </div>

          <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
            <div className="flex justify-between items-center mb-1">
              <strong className="text-[#F2F7F3]">Ball Detection & Trajectory Continuity</strong>
              <span className="font-mono text-[#65BFFF] font-bold">{(ball.f1_score * 100).toFixed(1)}% F1</span>
            </div>
            <p className="text-[11px] text-[#9AAEA3] mb-2">Class 32 (sports ball). High sensitivity to motion blur and player occlusion.</p>
            <div className="flex justify-between text-[11px] font-mono text-[#9AAEA3]">
              <span>Precision: <strong>{(ball.precision * 100).toFixed(1)}%</strong></span>
              <span>Recall: <strong>{(ball.recall * 100).toFixed(1)}%</strong></span>
              <span>Inconclusive: {ball.inconclusive_count} frames</span>
            </div>
          </div>
        </div>
      </div>

      {/* Dataset Provenance & Integrity Statement */}
      <div className="bg-[#08110F] border border-[#263A30] p-4 rounded-xl">
        <h4 className="font-bold text-xs text-[#FFB547] mb-1 flex items-center gap-1.5">
          <Info className="w-3.5 h-3.5" />
          <span>Evaluation Dataset Provenance & Scientific Disclosure</span>
        </h4>
        <ul className="list-disc list-inside space-y-1 text-[#9AAEA3] text-[11px] leading-relaxed">
          {evalData.notes.map((note, idx) => (
            <li key={idx}>{note}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};
