import React from 'react';
import {
  Layers,
  AlertTriangle,
  Scale
} from 'lucide-react';

export const ProjectInfo: React.FC = () => {
  return (
    <div className="flex-1 p-4 lg:p-6 max-w-6xl mx-auto w-full flex flex-col gap-6 text-xs leading-relaxed">
      {/* Hero Banner */}
      <div className="bg-[#101F1A] border border-[#263A30] p-6 rounded-2xl shadow-xl flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-[#0B3D2E] border border-[#C8FF3D] flex items-center justify-center text-[#C8FF3D] font-black text-sm">
            RV
          </div>
          <div>
            <h1 className="text-xl font-bold text-[#F2F7F3]">RefVision AI</h1>
            <p className="text-xs text-[#C8FF3D] font-semibold">
              Football Decision Intelligence & Counterfactual Replay System
            </p>
          </div>
        </div>

        <blockquote className="border-l-2 border-[#C8FF3D] pl-3 py-1 my-1 text-sm font-medium italic text-[#F2F7F3] bg-[#08110F]/60 rounded-r">
          “Every Frame Matters. Every Decision Has Evidence.”
        </blockquote>

        <p className="text-[#9AAEA3] text-xs max-w-3xl">
          RefVision AI is a computer-vision research and decision-support platform designed to analyze controversial
          football match incidents using empirical video evidence, player tracking, geometric camera reasoning,
          and uncertainty-aware counterfactual analysis.
        </p>
      </div>

      {/* Core Architectural Pipeline */}
      <div className="bg-[#101F1A] border border-[#263A30] p-5 rounded-xl shadow-lg">
        <h2 className="text-sm font-bold text-[#F2F7F3] mb-4 flex items-center gap-2 border-b border-[#263A30] pb-2">
          <Layers className="w-4 h-4 text-[#C8FF3D]" />
          <span>Technical Architecture Pipeline</span>
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-[11px]">
          <div className="bg-[#08110F] p-3.5 rounded-lg border border-[#263A30] flex flex-col gap-2">
            <div className="flex items-center gap-2 font-bold text-[#C8FF3D]">
              <span className="w-5 h-5 rounded-full bg-[#0B3D2E] flex items-center justify-center text-[10px]">1</span>
              <span>Vision & Detection</span>
            </div>
            <p className="text-[#9AAEA3]">
              Ultralytics YOLOv8n object detection identifying Class 0 (players/referees) and Class 32 (sports ball).
              Extracts upper torso HSV/RGB histograms to cluster players into Attacking vs Defending teams.
            </p>
          </div>

          <div className="bg-[#08110F] p-3.5 rounded-lg border border-[#263A30] flex flex-col gap-2">
            <div className="flex items-center gap-2 font-bold text-[#65BFFF]">
              <span className="w-5 h-5 rounded-full bg-[#0B3D2E] flex items-center justify-center text-[10px]">2</span>
              <span>Tracking & Geometry</span>
            </div>
            <p className="text-[#9AAEA3]">
              ByteTrack centroid association maintaining continuous track IDs. 3×3 planar homography matrix $H$
              projecting 2D broadcast camera perspective to standardized 105m × 68m pitch coordinates in meters.
            </p>
          </div>

          <div className="bg-[#08110F] p-3.5 rounded-lg border border-[#263A30] flex flex-col gap-2">
            <div className="flex items-center gap-2 font-bold text-[#FFB547]">
              <span className="w-5 h-5 rounded-full bg-[#0B3D2E] flex items-center justify-center text-[10px]">3</span>
              <span>Counterfactual Engine</span>
            </div>
            <p className="text-[#9AAEA3]">
              Signature research feature evaluating decision stability across timing offsets (±1 to ±2 shutter frames)
              and positional tolerances (±15cm to ±30cm). Identifies sensitive decisions requiring human panel review.
            </p>
          </div>
        </div>
      </div>

      {/* IFAB Laws of the Game Compliance */}
      <div className="bg-[#101F1A] border border-[#263A30] p-5 rounded-xl shadow-lg">
        <h2 className="text-sm font-bold text-[#F2F7F3] mb-4 flex items-center gap-2 border-b border-[#263A30] pb-2">
          <Scale className="w-4 h-4 text-[#C8FF3D]" />
          <span>IFAB Laws of the Game Compliance</span>
        </h2>

        <div className="space-y-3 text-[11px] text-[#9AAEA3]">
          <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
            <strong className="text-[#F2F7F3] block mb-1">IFAB Law 11 — Offside Position:</strong>
            <p>
              An attacking player is in an offside position if any part of their head, body, or feet is in the opponents'
              half and nearer to the opponents' goal line than both the ball and the <strong>second-last opponent</strong>.
              Hands and arms of all players (including goalkeepers) are strictly excluded from the offside line.
            </p>
          </div>

          <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
            <strong className="text-[#F2F7F3] block mb-1">Distinction: Offside Position vs Offside Offence:</strong>
            <p>
              Being in an offside position is not an offence in itself. An offence occurs only when the player actively
              interferes with play, interferes with an opponent, or gains an advantage. RefVision AI labels geometric lines
              as "Offside Position", leaving contextual match phase judgements to the certified human referee.
            </p>
          </div>

          <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30]">
            <strong className="text-[#F2F7F3] block mb-1">IFAB Law 12 — Ball Contact & Deflections:</strong>
            <p>
              Ball velocity vectors are analyzed across consecutive frames to detect kinematic discontinuities.
              RefVision AI distinguishes intentional kicks from involuntary deflections and pitch bounces,
              categorizing evidence quality rather than making absolute claims without multi-angle telemetry.
            </p>
          </div>
        </div>
      </div>

      {/* Mandatory Ethical & Scientific Principles */}
      <div className="bg-[#08110F] border border-[#263A30] p-5 rounded-xl">
        <h2 className="text-sm font-bold text-[#FFB547] mb-3 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-[#FFB547]" />
          <span>Scientific Grounding & Limitations Notice</span>
        </h2>

        <ul className="list-disc list-inside space-y-1.5 text-[11px] text-[#9AAEA3]">
          <li><strong>No Arbitrary Predictions:</strong> RefVision AI never fabricates decision percentages or confidence scores. All outputs are derived from verified pixel coordinates and physical homography calculations.</li>
          <li><strong>Separation of AI & Human Verdicts:</strong> Preliminary computer vision estimations are kept completely distinct from human official verdicts. Recording a review verdict does not erase or alter the underlying model measurements.</li>
          <li><strong>Sensitivity ≠ Referee Error:</strong> If an incident's outcome flips under 1-frame timing perturbation, this proves high timing sensitivity, NOT proof that the referee made a mistake.</li>
          <li><strong>Explicit Uncalibrated Fallback:</strong> If camera perspective points cannot be verified, measurements are explicitly flagged as approximate image-space estimates.</li>
        </ul>
      </div>
    </div>
  );
};
