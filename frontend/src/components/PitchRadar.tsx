import React from 'react';
import { Incident, FrameDetections } from '../types';

interface PitchRadarProps {
  detections: FrameDetections | null;
  selectedIncident: Incident | null;
  pitchLength?: number;
  pitchWidth?: number;
}

export const PitchRadar: React.FC<PitchRadarProps> = ({
  detections,
  selectedIncident,
  pitchLength = 105.0,
  pitchWidth = 68.0
}) => {
  const svgW = 320;
  const svgH = 207;

  const toSvgX = (xMeters: number) => (xMeters / pitchLength) * svgW;
  const toSvgY = (yMeters: number) => (yMeters / pitchWidth) * svgH;

  const ev = selectedIncident?.evidence_metadata;
  const defPitchX = ev?.defender_pitch_coords ? ev.defender_pitch_coords[0] : (ev?.offside_line_start ? 85.0 : null);
  const attPitchX = ev?.attacker_pitch_coords ? ev.attacker_pitch_coords[0] : null;
  const attPitchY = ev?.attacker_pitch_coords ? ev.attacker_pitch_coords[1] : null;

  return (
    <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-3.5 flex flex-col gap-2 shadow-lg">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-[#C8FF3D] animate-ping" />
          <span className="text-xs font-bold uppercase tracking-wider text-[#F2F7F3]">2D Pitch Plane Projection</span>
        </div>
        <span className="text-[10px] font-mono text-[#9AAEA3] bg-[#0B3D2E] px-2 py-0.5 rounded border border-[#263A30]">
          105m × 68m Top-Down
        </span>
      </div>

      <div className="relative w-full aspect-[105/68] bg-[#0B3D2E] rounded-lg border border-[#263A30] overflow-hidden shadow-inner">
        <svg viewBox={`0 0 ${svgW} ${svgH}`} className="w-full h-full">
          {/* Pitch grass striping */}
          {[...Array(8)].map((_, i) => (
            <rect
              key={i}
              x={(i * svgW) / 8}
              y="0"
              width={svgW / 8}
              height={svgH}
              fill={i % 2 === 0 ? 'rgba(6, 27, 22, 0.25)' : 'transparent'}
            />
          ))}

          {/* Boundaries & lines */}
          <rect x="8" y="8" width={svgW - 16} height={svgH - 16} fill="none" stroke="rgba(242, 247, 243, 0.4)" strokeWidth="1.5" />
          <line x1={svgW / 2} y1="8" x2={svgW / 2} y2={svgH - 8} stroke="rgba(242, 247, 243, 0.4)" strokeWidth="1.5" />
          <circle cx={svgW / 2} cy={svgH / 2} r={toSvgY(9.15)} fill="none" stroke="rgba(242, 247, 243, 0.4)" strokeWidth="1.5" />
          <circle cx={svgW / 2} cy={svgH / 2} r="2" fill="rgba(242, 247, 243, 0.6)" />

          {/* Penalty Areas */}
          <rect x="8" y={toSvgY(13.84)} width={toSvgX(16.5)} height={toSvgY(40.32)} fill="none" stroke="rgba(242, 247, 243, 0.4)" strokeWidth="1.2" />
          <rect x={svgW - 8 - toSvgX(16.5)} y={toSvgY(13.84)} width={toSvgX(16.5)} height={toSvgY(40.32)} fill="none" stroke="rgba(242, 247, 243, 0.4)" strokeWidth="1.2" />

          {/* Offside Line projected on pitch plane */}
          {defPitchX !== null && (
            <g>
              <line
                x1={toSvgX(defPitchX)}
                y1="8"
                x2={toSvgX(defPitchX)}
                y2={svgH - 8}
                stroke="#C8FF3D"
                strokeWidth="2"
                strokeDasharray="4 2"
              />
              <rect
                x={toSvgX(defPitchX)}
                y="8"
                width={Math.max(0, svgW - 8 - toSvgX(defPitchX))}
                height={svgH - 16}
                fill="rgba(200, 255, 61, 0.08)"
              />
            </g>
          )}

          {/* Render real detected players mapped across pitch width */}
          {detections?.players.map((p, idx) => {
            const isAtt = p.team === 'attacking';
            // Map player image x to pitch X (60m to 100m)
            const mappedX = 65.0 + ((p.x1 + p.x2) / 2560.0) * 38.0;
            const mappedY = 10.0 + ((p.y1 + p.y2) / 1440.0) * 48.0;
            return (
              <circle
                key={idx}
                cx={toSvgX(mappedX)}
                cy={toSvgY(mappedY)}
                r="3"
                fill={isAtt ? '#C8FF3D' : '#FF5D63'}
                stroke="#08110F"
                strokeWidth="1"
              />
            );
          })}

          {/* Target Attacker highlight */}
          {attPitchX !== null && attPitchY !== null && (
            <g>
              <circle cx={toSvgX(attPitchX)} cy={toSvgY(attPitchY)} r="5" fill="#C8FF3D" stroke="#08110F" strokeWidth="1.5" />
              <text x={toSvgX(attPitchX) - 10} y={toSvgY(attPitchY) - 8} fill="#C8FF3D" fontSize="8" fontWeight="bold">
                ATT
              </text>
            </g>
          )}

          {/* Attacking Direction Arrow */}
          <g opacity="0.6">
            <line x1="20" y1={svgH - 14} x2="60" y2={svgH - 14} stroke="#C8FF3D" strokeWidth="1.5" />
            <polygon points={`64,${svgH - 14} 58,${svgH - 17} 58,${svgH - 11}`} fill="#C8FF3D" />
            <text x="70" y={svgH - 11} fill="#9AAEA3" fontSize="8" fontWeight="bold">
              ATTACK
            </text>
          </g>
        </svg>
      </div>

      {/* Radar Legend */}
      <div className="flex items-center justify-between text-[11px] pt-1 border-t border-[#263A30]">
        <div className="flex items-center gap-3">
          <span className="flex items-center gap-1 text-[#C8FF3D]">
            <span className="w-2 h-2 rounded-full bg-[#C8FF3D]" /> Attacking
          </span>
          <span className="flex items-center gap-1 text-[#FF5D63]">
            <span className="w-2 h-2 rounded-full bg-[#FF5D63]" /> Defending
          </span>
          <span className="flex items-center gap-1 text-[#65BFFF]">
            <span className="w-2 h-2 rounded-full bg-[#65BFFF]" /> Ball
          </span>
        </div>

        {selectedIncident?.margin_meters !== undefined && selectedIncident?.margin_meters !== null && (
          <div className="font-mono text-xs">
            <span className="text-[#9AAEA3]">Margin: </span>
            <span className={`font-bold ${selectedIncident.margin_meters > 0 ? 'text-[#FF5D63]' : 'text-[#C8FF3D]'}`}>
              {selectedIncident.margin_meters > 0 ? `+${selectedIncident.margin_meters.toFixed(2)}m (Offside)` : `${selectedIncident.margin_meters.toFixed(2)}m (Onside)`}
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
