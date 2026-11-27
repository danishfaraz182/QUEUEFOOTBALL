import React, { useRef, useState, useEffect, useCallback } from 'react';
import {
  Play,
  Pause,
  SkipBack,
  SkipForward,
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Camera,
  Layers,
  Crosshair,
  Volume2,
  VolumeX
} from 'lucide-react';
import { Video, FrameDetections, Incident } from '../types';
import { api } from '../services/api';

interface VideoPlayerProps {
  video: Video;
  currentFrame: number;
  setCurrentFrame: (frame: number) => void;
  incidents: Incident[];
  onSelectIncident: (inc: Incident) => void;
  selectedIncident: Incident | null;
  activePassFrame?: number | null;
  onSetPassFrame?: (frame: number) => void;
}

export const VideoPlayer: React.FC<VideoPlayerProps> = ({
  video,
  currentFrame,
  setCurrentFrame,
  incidents,
  onSelectIncident,
  selectedIncident,
  activePassFrame,
  onSetPassFrame
}) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackRate, setPlaybackRate] = useState(1.0);
  const [isMuted, setIsMuted] = useState(true);
  const [detections, setDetections] = useState<FrameDetections | null>(null);
  const [showBoxes, setShowBoxes] = useState(true);
  const [showOffsideLine, setShowOffsideLine] = useState(true);

  const fps = video.fps || 25.0;
  const totalFrames = video.frame_count || 1;

  // Sync video time when currentFrame changes externally
  const syncVideoToFrame = useCallback((frameIdx: number) => {
    if (videoRef.current) {
      const targetTime = frameIdx / fps;
      if (Math.abs(videoRef.current.currentTime - targetTime) > (1.0 / (fps * 2))) {
        videoRef.current.currentTime = targetTime;
      }
    }
  }, [fps]);

  // Fetch frame detections when currentFrame updates
  useEffect(() => {
    let isCancelled = false;
    api.getFrameDetections(video.id, currentFrame)
      .then((data) => {
        if (!isCancelled) setDetections(data);
      })
      .catch(() => {
        if (!isCancelled) setDetections(null);
      });
    return () => { isCancelled = true; };
  }, [video.id, currentFrame]);

  // Video timeupdate handler
  const handleTimeUpdate = () => {
    if (videoRef.current) {
      const frame = Math.min(totalFrames - 1, Math.round(videoRef.current.currentTime * fps));
      if (frame !== currentFrame) {
        setCurrentFrame(frame);
      }
    }
  };

  const togglePlay = () => {
    if (videoRef.current) {
      if (isPlaying) {
        videoRef.current.pause();
      } else {
        videoRef.current.play();
      }
      setIsPlaying(!isPlaying);
    }
  };

  const stepFrame = (delta: number) => {
    if (videoRef.current && isPlaying) {
      videoRef.current.pause();
      setIsPlaying(false);
    }
    const nextFrame = Math.max(0, Math.min(totalFrames - 1, currentFrame + delta));
    setCurrentFrame(nextFrame);
    syncVideoToFrame(nextFrame);
  };

  const changeSpeed = (rate: number) => {
    setPlaybackRate(rate);
    if (videoRef.current) {
      videoRef.current.playbackRate = rate;
    }
  };

  // Canvas overlay rendering
  useEffect(() => {
    const canvas = canvasRef.current;
    const videoEl = videoRef.current;
    if (!canvas || !videoEl) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const w = canvas.width;
    const h = canvas.height;
    ctx.clearRect(0, 0, w, h);

    if (!detections) return;

    const scaleX = w / (video.width || 1280);
    const scaleY = h / (video.height || 720);

    // 1. Offside Line
    if (showOffsideLine && selectedIncident?.evidence_metadata?.offside_line_start) {
      const start = selectedIncident.evidence_metadata.offside_line_start;
      const end = selectedIncident.evidence_metadata.offside_line_end;
      if (start && end) {
        ctx.save();
        ctx.lineWidth = 3;
        ctx.strokeStyle = '#C8FF3D';
        ctx.setLineDash([8, 4]);
        ctx.beginPath();
        ctx.moveTo(start[0] * scaleX, start[1] * scaleY);
        ctx.lineTo(end[0] * scaleX, end[1] * scaleY);
        ctx.stroke();

        ctx.setLineDash([]);
        ctx.fillStyle = '#08110F';
        ctx.strokeStyle = '#C8FF3D';
        ctx.lineWidth = 1;
        const lx = start[0] * scaleX + 10;
        const ly = Math.min(h - 20, Math.max(30, start[1] * scaleY));
        ctx.fillRect(lx, ly - 16, 110, 22);
        ctx.strokeRect(lx, ly - 16, 110, 22);
        ctx.fillStyle = '#C8FF3D';
        ctx.font = 'bold 11px sans-serif';
        ctx.fillText('VAR OFFSIDE LINE', lx + 6, ly - 1);
        ctx.restore();
      }
    }

    // 2. Player Bounding Boxes
    if (showBoxes && detections.players) {
      detections.players.forEach((p) => {
        const x1 = p.x1 * scaleX;
        const y1 = p.y1 * scaleY;
        const bw = (p.x2 - p.x1) * scaleX;
        const bh = (p.y2 - p.y1) * scaleY;

        let strokeColor = '#9AAEA3';
        let teamTag = 'PLAYER';

        if (p.team === 'attacking') {
          strokeColor = '#C8FF3D';
          teamTag = 'ATTACKER';
        } else if (p.team === 'defending') {
          strokeColor = '#FF5D63';
          teamTag = 'DEFENDER';
        } else if (p.team === 'goalkeeper') {
          strokeColor = '#FFB547';
          teamTag = 'GK';
        } else if (p.team === 'referee') {
          strokeColor = '#65BFFF';
          teamTag = 'REF';
        }

        const isTargetAttacker = selectedIncident?.evidence_metadata?.attacker_id === p.track_id;
        const isSecondLastDef = selectedIncident?.evidence_metadata?.second_last_defender_id === p.track_id;

        ctx.lineWidth = isTargetAttacker || isSecondLastDef ? 3 : 1.5;
        ctx.strokeStyle = isTargetAttacker ? '#C8FF3D' : (isSecondLastDef ? '#FF5D63' : strokeColor);
        ctx.strokeRect(x1, y1, bw, bh);

        const badgeText = isSecondLastDef ? '2nd-LAST DEFENDER' : (isTargetAttacker ? 'TARGET ATTACKER' : `${teamTag} #${p.track_id ?? '?'}`);
        ctx.font = 'bold 10px monospace';
        const textWidth = ctx.measureText(badgeText).width;

        ctx.fillStyle = 'rgba(8, 17, 15, 0.85)';
        ctx.fillRect(x1, Math.max(0, y1 - 16), textWidth + 8, 16);
        ctx.fillStyle = isTargetAttacker ? '#C8FF3D' : (isSecondLastDef ? '#FF5D63' : strokeColor);
        ctx.fillText(badgeText, x1 + 4, Math.max(12, y1 - 4));

        if (isTargetAttacker || isSecondLastDef) {
          ctx.beginPath();
          ctx.arc(x1 + bw / 2, y1 + bh, 4, 0, Math.PI * 2);
          ctx.fillStyle = isTargetAttacker ? '#C8FF3D' : '#FF5D63';
          ctx.fill();
        }
      });
    }

    // 3. Ball Detection
    if (showBoxes && detections.ball) {
      const b = detections.ball;
      const bx = ((b.x1 + b.x2) / 2) * scaleX;
      const by = ((b.y1 + b.y2) / 2) * scaleY;
      const br = Math.max(5, ((b.x2 - b.x1) / 2) * scaleX);

      ctx.save();
      ctx.beginPath();
      ctx.arc(bx, by, br + 3, 0, Math.PI * 2);
      ctx.strokeStyle = '#65BFFF';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(bx, by, 3, 0, Math.PI * 2);
      ctx.fillStyle = '#65BFFF';
      ctx.fill();

      ctx.fillStyle = 'rgba(8, 17, 15, 0.85)';
      ctx.fillRect(bx + br + 4, by - 8, 36, 16);
      ctx.fillStyle = '#65BFFF';
      ctx.font = 'bold 9px monospace';
      ctx.fillText('BALL', bx + br + 8, by + 4);
      ctx.restore();
    }
  }, [detections, showBoxes, showOffsideLine, selectedIncident, video.width, video.height]);

  const captureEvidenceFrame = () => {
    const videoEl = videoRef.current;
    const canvas = canvasRef.current;
    if (!videoEl || !canvas) return;

    const tempCanvas = document.createElement('canvas');
    tempCanvas.width = video.width || 1280;
    tempCanvas.height = video.height || 720;
    const ctx = tempCanvas.getContext('2d');
    if (!ctx) return;

    ctx.drawImage(videoEl, 0, 0, tempCanvas.width, tempCanvas.height);
    ctx.drawImage(canvas, 0, 0, tempCanvas.width, tempCanvas.height);

    ctx.fillStyle = 'rgba(8, 17, 15, 0.85)';
    ctx.fillRect(20, tempCanvas.height - 45, 480, 30);
    ctx.fillStyle = '#C8FF3D';
    ctx.font = 'bold 12px monospace';
    const timestamp = (currentFrame / fps).toFixed(2);
    ctx.fillText(`RefVision AI | Frame #${currentFrame} (${timestamp}s) | ${video.original_filename}`, 30, tempCanvas.height - 25);

    const dataUrl = tempCanvas.toDataURL('image/jpeg', 0.95);
    const a = document.createElement('a');
    a.href = dataUrl;
    a.download = `refvision_evidence_frame_${currentFrame}.jpg`;
    a.click();
  };

  const toggleFullscreen = () => {
    if (!containerRef.current) return;
    if (!document.fullscreenElement) {
      containerRef.current.requestFullscreen();
    } else {
      document.exitFullscreen();
    }
  };

  const currentSeconds = currentFrame / fps;

  return (
    <div ref={containerRef} className="flex flex-col bg-[#08110F] border border-[#263A30] rounded-xl overflow-hidden shadow-2xl">
      {/* Video Viewport & Overlays */}
      <div className="relative aspect-video w-full bg-black flex items-center justify-center overflow-hidden">
        <video
          ref={videoRef}
          src={api.getVideoStreamUrl(video.id)}
          className="w-full h-full object-contain"
          playsInline
          muted={isMuted}
          onTimeUpdate={handleTimeUpdate}
          onEnded={() => setIsPlaying(false)}
        />
        <canvas
          ref={canvasRef}
          width={video.width || 1280}
          height={video.height || 720}
          className="absolute inset-0 w-full h-full object-contain pointer-events-none"
        />

        {/* Shutter / Frame Info HUD */}
        <div className="absolute top-3 right-3 bg-[#08110F]/90 border border-[#263A30] rounded-lg px-3 py-1.5 flex items-center gap-3 backdrop-blur-sm text-xs">
          <div>
            <span className="text-[#9AAEA3] text-[10px] block uppercase">Event Frame</span>
            <span className="font-mono font-bold text-[#C8FF3D]">#{currentFrame}</span>
            <span className="text-[#9AAEA3] text-[10px]"> / {totalFrames}</span>
          </div>
          <div className="border-l border-[#263A30] pl-3">
            <span className="text-[#9AAEA3] text-[10px] block uppercase">Timestamp</span>
            <span className="font-mono font-semibold text-[#F2F7F3]">{currentSeconds.toFixed(3)}s</span>
          </div>
          <div className="border-l border-[#263A30] pl-3">
            <span className="text-[#9AAEA3] text-[10px] block uppercase">FPS</span>
            <span className="font-mono text-[#F2F7F3]">{fps.toFixed(1)}</span>
          </div>
        </div>

        {/* Active Overlay Flags */}
        <div className="absolute top-3 left-3 flex items-center gap-1.5">
          {showOffsideLine && selectedIncident && (
            <span className="bg-[#0B3D2E]/90 text-[#C8FF3D] border border-[#C8FF3D]/40 text-[11px] font-semibold px-2 py-0.5 rounded shadow">
              VAR Line Active
            </span>
          )}
          {activePassFrame !== undefined && activePassFrame !== null && (
            <span className="bg-[#101F1A]/90 text-[#FFB547] border border-[#FFB547]/40 text-[11px] font-semibold px-2 py-0.5 rounded shadow">
              Pass Kick Frame: #{activePassFrame}
            </span>
          )}
        </div>
      </div>

      {/* Interactive Timeline & Incident Markers */}
      <div className="bg-[#101F1A] border-t border-[#263A30] px-4 pt-3 pb-2">
        <div className="relative flex items-center">
          <input
            type="range"
            min={0}
            max={totalFrames - 1}
            value={currentFrame}
            onChange={(e) => {
              const f = parseInt(e.target.value);
              setCurrentFrame(f);
              syncVideoToFrame(f);
            }}
            className="w-full h-2 bg-[#263A30] rounded-lg appearance-none cursor-pointer accent-[#C8FF3D] z-10"
          />

          {incidents.map((inc) => {
            const leftPct = (inc.frame_index / Math.max(1, totalFrames - 1)) * 100;
            const isSelected = selectedIncident?.id === inc.id;
            return (
              <button
                key={inc.id}
                onClick={() => {
                  onSelectIncident(inc);
                  setCurrentFrame(inc.frame_index);
                  syncVideoToFrame(inc.frame_index);
                }}
                title={`${inc.incident_type.toUpperCase()}: ${inc.title} (Frame #${inc.frame_index})`}
                style={{ left: `${leftPct}%` }}
                className={`absolute -top-1.5 -ml-1.5 w-3 h-5 rounded-sm transition-transform cursor-pointer z-20 ${
                  isSelected
                    ? 'bg-[#C8FF3D] ring-2 ring-[#C8FF3D]/50 scale-125'
                    : (inc.incident_type === 'offside' ? 'bg-[#FF5D63]' : 'bg-[#FFB547]')
                } hover:scale-150`}
              />
            );
          })}
        </div>
      </div>

      {/* Controls Bar */}
      <div className="bg-[#061B16] px-4 py-2.5 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => stepFrame(-5)}
            title="Step -5 Frames"
            className="p-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30]"
          >
            <SkipBack className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => stepFrame(-1)}
            title="Step -1 Frame (Precise Shutter)"
            className="px-2 py-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] flex items-center gap-1 font-mono text-[11px]"
          >
            <ChevronLeft className="w-3.5 h-3.5 text-[#C8FF3D]" />
            -1f
          </button>

          <button
            onClick={togglePlay}
            className={`p-2 rounded-lg font-semibold flex items-center justify-center transition-all ${
              isPlaying
                ? 'bg-[#FFB547] text-[#08110F]'
                : 'bg-[#C8FF3D] hover:bg-[#b5eb32] text-[#08110F]'
            }`}
          >
            {isPlaying ? <Pause className="w-4 h-4 fill-current" /> : <Play className="w-4 h-4 fill-current" />}
          </button>

          <button
            onClick={() => stepFrame(1)}
            title="Step +1 Frame (Precise Shutter)"
            className="px-2 py-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] flex items-center gap-1 font-mono text-[11px]"
          >
            +1f
            <ChevronRight className="w-3.5 h-3.5 text-[#C8FF3D]" />
          </button>
          <button
            onClick={() => stepFrame(5)}
            title="Step +5 Frames"
            className="p-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30]"
          >
            <SkipForward className="w-3.5 h-3.5" />
          </button>

          <div className="flex items-center gap-1 ml-3 border-l border-[#263A30] pl-3">
            {[0.25, 0.5, 1.0, 2.0].map((rate) => (
              <button
                key={rate}
                onClick={() => changeSpeed(rate)}
                className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-medium transition-colors ${
                  playbackRate === rate
                    ? 'bg-[#0B3D2E] text-[#C8FF3D] border border-[#C8FF3D]/40'
                    : 'text-[#9AAEA3] hover:text-[#F2F7F3]'
                }`}
              >
                {rate}x
              </button>
            ))}
          </div>

          <button
            onClick={() => setIsMuted(!isMuted)}
            className="p-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30] ml-1"
          >
            {isMuted ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
          </button>
        </div>

        <div className="flex items-center gap-2">
          {onSetPassFrame && (
            <button
              onClick={() => onSetPassFrame(currentFrame)}
              title="Set current video frame as the pass kick moment"
              className="px-2.5 py-1 rounded bg-[#101F1A] hover:bg-[#142822] text-[#FFB547] hover:text-white border border-[#FFB547]/40 flex items-center gap-1 text-[11px] font-medium"
            >
              <Crosshair className="w-3 h-3 text-[#FFB547]" />
              Set as Pass Frame (#{currentFrame})
            </button>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowBoxes(!showBoxes)}
            className={`px-2 py-1 rounded text-[11px] flex items-center gap-1 border transition-colors ${
              showBoxes
                ? 'bg-[#0B3D2E] text-[#C8FF3D] border-[#C8FF3D]/40'
                : 'bg-[#101F1A] text-[#9AAEA3] border-[#263A30]'
            }`}
          >
            <Layers className="w-3 h-3" />
            Boxes
          </button>

          <button
            onClick={() => setShowOffsideLine(!showOffsideLine)}
            className={`px-2 py-1 rounded text-[11px] flex items-center gap-1 border transition-colors ${
              showOffsideLine
                ? 'bg-[#0B3D2E] text-[#C8FF3D] border-[#C8FF3D]/40'
                : 'bg-[#101F1A] text-[#9AAEA3] border-[#263A30]'
            }`}
          >
            <Crosshair className="w-3 h-3" />
            Offside Line
          </button>

          <button
            onClick={captureEvidenceFrame}
            title="Export forensic evidence frame screenshot"
            className="p-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#65BFFF] border border-[#263A30]"
          >
            <Camera className="w-3.5 h-3.5" />
          </button>

          <button
            onClick={toggleFullscreen}
            title="Fullscreen"
            className="p-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30]"
          >
            <Maximize2 className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
};
