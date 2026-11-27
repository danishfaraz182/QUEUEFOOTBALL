import React from 'react';
import {
  PlayCircle,
  Search,
  GitBranch,
  ShieldCheck,
  BarChart3,
  Info,
  Activity,
  Upload,
  RefreshCw
} from 'lucide-react';
import { Video } from '../types';

interface NavbarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  activeVideo: Video | null;
  onUploadClick: () => void;
  onLoadDemoClick: () => void;
  isProcessing: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentTab,
  setCurrentTab,
  activeVideo,
  onUploadClick,
  onLoadDemoClick,
  isProcessing
}) => {
  const tabs = [
    { id: 'studio', label: 'Match Studio', icon: PlayCircle },
    { id: 'explorer', label: 'Incident Explorer', icon: Search },
    { id: 'counterfactual', label: 'Counterfactual Lab', icon: GitBranch },
    { id: 'audit', label: 'Decision Audit', icon: ShieldCheck },
    { id: 'evaluation', label: 'Model Evaluation', icon: BarChart3 },
    { id: 'info', label: 'Project Info', icon: Info },
  ];

  return (
    <header className="bg-[#061B16] border-b border-[#263A30] px-4 py-2.5 flex items-center justify-between sticky top-0 z-40">
      {/* Brand Identity */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded bg-[#0B3D2E] border border-[#C8FF3D] flex items-center justify-center text-[#C8FF3D] font-black text-lg shadow-sm">
            RV
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-[#F2F7F3] text-base tracking-tight">RefVision AI</span>
              <span className="text-[10px] uppercase font-semibold px-1.5 py-0.5 rounded bg-[#0B3D2E] text-[#C8FF3D] border border-[#263A30]">
                VAR Intelligence
              </span>
            </div>
            <div className="text-[11px] text-[#9AAEA3] hidden sm:block">
              Every Frame Matters. Every Decision Has Evidence.
            </div>
          </div>
        </div>

        {/* Active match badge */}
        {activeVideo && (
          <div className="hidden lg:flex items-center gap-2 ml-4 pl-4 border-l border-[#263A30] text-xs">
            <span className="text-[#9AAEA3]">Active Clip:</span>
            <span className="font-mono text-[#F2F7F3] bg-[#101F1A] px-2 py-0.5 rounded border border-[#263A30] truncate max-w-[180px]">
              {activeVideo.original_filename}
            </span>
            {isProcessing ? (
              <span className="flex items-center gap-1.5 text-[#FFB547] text-[11px] font-medium bg-[#FFB547]/10 px-2 py-0.5 rounded border border-[#FFB547]/30 animate-pulse">
                <RefreshCw className="w-3 h-3 animate-spin" />
                Analyzing ({activeVideo.progress_pct}%)
              </span>
            ) : (
              <span className="flex items-center gap-1 text-[#C8FF3D] text-[11px] bg-[#C8FF3D]/10 px-2 py-0.5 rounded border border-[#C8FF3D]/30">
                <Activity className="w-3 h-3" />
                Ready
              </span>
            )}
          </div>
        )}
      </div>

      {/* Main Navigation Tabs */}
      <nav className="flex items-center gap-1 bg-[#101F1A] p-1 rounded-lg border border-[#263A30]">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = currentTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setCurrentTab(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                isActive
                  ? 'bg-[#0B3D2E] text-[#C8FF3D] border border-[#C8FF3D]/40 shadow-sm'
                  : 'text-[#9AAEA3] hover:text-[#F2F7F3] hover:bg-[#142822]'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span className="hidden md:inline">{tab.label}</span>
            </button>
          );
        })}
      </nav>

      {/* Action Controls */}
      <div className="flex items-center gap-2">
        <button
          onClick={onLoadDemoClick}
          title="Load pre-calibrated football VAR incident clip"
          className="px-2.5 py-1.5 text-xs font-medium rounded bg-[#101F1A] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30] flex items-center gap-1.5 transition-colors"
        >
          <RefreshCw className="w-3.5 h-3.5 text-[#C8FF3D]" />
          <span className="hidden xl:inline">Load Demo Incident</span>
        </button>

        <button
          onClick={onUploadClick}
          className="px-3 py-1.5 text-xs font-semibold rounded bg-[#C8FF3D] hover:bg-[#b5eb32] text-[#08110F] flex items-center gap-1.5 shadow transition-colors"
        >
          <Upload className="w-3.5 h-3.5" />
          <span>Upload Video</span>
        </button>
      </div>
    </header>
  );
};
