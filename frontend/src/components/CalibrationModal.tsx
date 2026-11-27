import React, { useState } from 'react';
import { X, Check, Crosshair } from 'lucide-react';
import { Video } from '../types';
import { api } from '../services/api';

interface CalibrationModalProps {
  video: Video;
  isOpen: boolean;
  onClose: () => void;
  onCalibrationSaved: (updatedVideo: Video) => void;
}

export const CalibrationModal: React.FC<CalibrationModalProps> = ({
  video,
  isOpen,
  onClose,
  onCalibrationSaved
}) => {
  const w = video.width || 1280;
  const h = video.height || 720;

  // Hooks must be called unconditionally before early return
  const [points, setPoints] = useState([
    { name: 'Penalty Box Top Corner', image_x: Math.round(w * 0.65), image_y: Math.round(h * 0.20), pitch_x: 88.5, pitch_y: 13.84 },
    { name: 'Penalty Box Bottom Corner', image_x: Math.round(w * 0.58), image_y: Math.round(h * 0.88), pitch_x: 88.5, pitch_y: 54.16 },
    { name: 'Goal Line Top Corner', image_x: Math.round(w * 0.90), image_y: Math.round(h * 0.15), pitch_x: 105.0, pitch_y: 0.0 },
    { name: 'Goal Line Bottom Corner', image_x: Math.round(w * 0.82), image_y: Math.round(h * 0.95), pitch_x: 105.0, pitch_y: 68.0 },
  ]);

  const [isSaving, setIsSaving] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  if (!isOpen) return null;

  const handlePointChange = (idx: number, field: string, value: number) => {
    const updated = [...points];
    updated[idx] = { ...updated[idx], [field]: value };
    setPoints(updated);
  };

  const saveCalibration = async () => {
    setIsSaving(true);
    setErrorMsg(null);
    try {
      const updatedVideo = await api.calibratePitch(video.id, points);
      onCalibrationSaved(updatedVideo);
      onClose();
    } catch (err: any) {
      setErrorMsg(err.message || 'Calibration computation failed');
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
      <div className="bg-[#101F1A] border border-[#263A30] rounded-xl max-w-xl w-full p-5 shadow-2xl text-xs">
        <div className="flex items-center justify-between border-b border-[#263A30] pb-3 mb-4">
          <div className="flex items-center gap-2">
            <Crosshair className="w-4 h-4 text-[#C8FF3D]" />
            <h3 className="text-sm font-bold text-[#F2F7F3]">Pitch Homography Calibration</h3>
          </div>
          <button onClick={onClose} className="p-1 rounded text-[#9AAEA3] hover:text-[#F2F7F3]">
            <X className="w-4 h-4" />
          </button>
        </div>

        <p className="text-[11px] text-[#9AAEA3] mb-4">
          Establish metric coordinate projection (in meters) from 4 visible pitch boundary landmarks.
          The calculated 3×3 planar homography matrix allows offside lines to be drawn orthogonally across the field.
        </p>

        {errorMsg && (
          <div className="bg-[#FF5D63]/15 text-[#FF5D63] border border-[#FF5D63]/40 p-2.5 rounded-lg mb-4 text-xs">
            {errorMsg}
          </div>
        )}

        <div className="space-y-3 mb-6">
          {points.map((pt, idx) => (
            <div key={idx} className="bg-[#08110F] p-3 rounded-lg border border-[#263A30] grid grid-cols-12 gap-2 items-center">
              <span className="col-span-4 font-semibold text-[#F2F7F3] truncate">{pt.name}</span>
              <div className="col-span-4 flex items-center gap-1 font-mono">
                <span className="text-[#9AAEA3] text-[10px]">Img(x,y):</span>
                <input
                  type="number"
                  value={pt.image_x}
                  onChange={(e) => handlePointChange(idx, 'image_x', parseInt(e.target.value) || 0)}
                  className="w-14 bg-[#142822] text-[#C8FF3D] px-1 py-0.5 rounded border border-[#263A30] text-center"
                />
                <input
                  type="number"
                  value={pt.image_y}
                  onChange={(e) => handlePointChange(idx, 'image_y', parseInt(e.target.value) || 0)}
                  className="w-14 bg-[#142822] text-[#C8FF3D] px-1 py-0.5 rounded border border-[#263A30] text-center"
                />
              </div>
              <div className="col-span-4 flex items-center gap-1 font-mono">
                <span className="text-[#9AAEA3] text-[10px]">Pitch(m):</span>
                <input
                  type="number"
                  value={pt.pitch_x}
                  onChange={(e) => handlePointChange(idx, 'pitch_x', parseFloat(e.target.value) || 0)}
                  className="w-14 bg-[#142822] text-[#65BFFF] px-1 py-0.5 rounded border border-[#263A30] text-center"
                />
                <input
                  type="number"
                  value={pt.pitch_y}
                  onChange={(e) => handlePointChange(idx, 'pitch_y', parseFloat(e.target.value) || 0)}
                  className="w-14 bg-[#142822] text-[#65BFFF] px-1 py-0.5 rounded border border-[#263A30] text-center"
                />
              </div>
            </div>
          ))}
        </div>

        <div className="flex items-center justify-end gap-2 border-t border-[#263A30] pt-3">
          <button
            onClick={onClose}
            className="px-3 py-1.5 rounded bg-[#101F1A] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30]"
          >
            Cancel
          </button>
          <button
            onClick={saveCalibration}
            disabled={isSaving}
            className="px-4 py-1.5 rounded bg-[#C8FF3D] text-[#08110F] font-bold flex items-center gap-1.5 shadow"
          >
            {isSaving ? 'Calculating...' : <><Check className="w-3.5 h-3.5" /> Apply Homography</>}
          </button>
        </div>
      </div>
    </div>
  );
};
