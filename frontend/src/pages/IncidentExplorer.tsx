import React, { useState, useMemo } from 'react';
import {
  Search,
  Filter,
  PlayCircle,
  GitBranch,
  Compass,
  FileSpreadsheet,
  FileText
} from 'lucide-react';
import { Incident } from '../types';
import { api } from '../services/api';

interface IncidentExplorerProps {
  incidents: Incident[];
  onOpenInStudio: (inc: Incident) => void;
  onOpenCounterfactual: (inc: Incident) => void;
  onDeleteIncident?: (id: string) => void;
}

export const IncidentExplorer: React.FC<IncidentExplorerProps> = ({
  incidents,
  onOpenInStudio,
  onOpenCounterfactual,
  onDeleteIncident
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState<string>('all');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [sortBy, setSortBy] = useState<'recent' | 'frame' | 'margin'>('recent');

  const filteredIncidents = useMemo(() => {
    return incidents
      .filter((inc) => {
        const matchesSearch =
          inc.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
          (inc.video_filename && inc.video_filename.toLowerCase().includes(searchQuery.toLowerCase())) ||
          inc.ai_assessment.toLowerCase().includes(searchQuery.toLowerCase());

        const matchesType = typeFilter === 'all' || inc.incident_type === typeFilter;
        const matchesStatus = statusFilter === 'all' || inc.status === statusFilter;

        return matchesSearch && matchesType && matchesStatus;
      })
      .sort((a, b) => {
        if (sortBy === 'frame') return a.frame_index - b.frame_index;
        if (sortBy === 'margin') return Math.abs(a.margin_meters || 0) - Math.abs(b.margin_meters || 0);
        return new Date(b.created_at).getTime() - new Date(a.created_at).getTime();
      });
  }, [incidents, searchQuery, typeFilter, statusFilter, sortBy]);

  const downloadReport = (incidentId: string, format: 'html' | 'json' | 'csv') => {
    window.open(api.getIncidentReportUrl(incidentId, format), '_blank');
  };

  return (
    <div className="flex-1 p-6 max-w-7xl mx-auto w-full flex flex-col gap-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#263A30] pb-4">
        <div>
          <h1 className="text-xl font-bold text-[#F2F7F3] flex items-center gap-2">
            <span>Incident Explorer</span>
            <span className="text-xs bg-[#0B3D2E] text-[#C8FF3D] border border-[#263A30] px-2 py-0.5 rounded font-mono">
              {filteredIncidents.length} Records
            </span>
          </h1>
          <p className="text-xs text-[#9AAEA3] mt-1">
            Search, filter, and inspect verified video incidents, offside reconstructions, and review verdicts.
          </p>
        </div>

        {/* Search Bar */}
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-[#9AAEA3]" />
          <input
            type="text"
            placeholder="Search match, incident, or finding..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-[#101F1A] border border-[#263A30] rounded-lg pl-9 pr-3 py-1.5 text-xs text-[#F2F7F3] placeholder-[#9AAEA3] focus:border-[#C8FF3D] focus:outline-none"
          />
        </div>
      </div>

      {/* Filter Chips Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 text-xs bg-[#101F1A] p-3 rounded-xl border border-[#263A30]">
        {/* Category Pills */}
        <div className="flex items-center gap-1.5 flex-wrap">
          <span className="text-[#9AAEA3] text-[11px] font-semibold mr-1 flex items-center gap-1">
            <Filter className="w-3 h-3" /> Category:
          </span>
          {['all', 'offside', 'ball_touch', 'foul_challenge'].map((cat) => (
            <button
              key={cat}
              onClick={() => setTypeFilter(cat)}
              className={`px-2.5 py-1 rounded-md text-xs font-medium capitalize transition-colors ${
                typeFilter === cat
                  ? 'bg-[#0B3D2E] text-[#C8FF3D] border border-[#C8FF3D]/40'
                  : 'bg-[#08110F] text-[#9AAEA3] hover:text-[#F2F7F3] border border-[#263A30]'
              }`}
            >
              {cat === 'all' ? 'All' : cat.replace('_', ' ')}
            </button>
          ))}
        </div>

        {/* Status Filters & Sort */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1">
            <span className="text-[#9AAEA3] text-[11px] font-semibold">Status:</span>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="bg-[#08110F] border border-[#263A30] text-[#F2F7F3] rounded px-2 py-1 text-xs focus:outline-none"
            >
              <option value="all">All Statuses</option>
              <option value="evidence_available">Evidence Available</option>
              <option value="requires_review">Requires Review</option>
              <option value="reviewed_by_human">Reviewed by Human</option>
              <option value="inconclusive">Inconclusive</option>
            </select>
          </div>

          <div className="flex items-center gap-1">
            <span className="text-[#9AAEA3] text-[11px] font-semibold">Sort:</span>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="bg-[#08110F] border border-[#263A30] text-[#F2F7F3] rounded px-2 py-1 text-xs focus:outline-none"
            >
              <option value="recent">Most Recent</option>
              <option value="frame">Event Frame</option>
              <option value="margin">Tightest Margin</option>
            </select>
          </div>
        </div>
      </div>

      {/* Incidents Grid */}
      {filteredIncidents.length === 0 ? (
        <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-12 text-center text-[#9AAEA3]">
          <Compass className="w-12 h-12 text-[#263A30] mx-auto mb-3" />
          <h3 className="text-base font-bold text-[#F2F7F3] mb-1">No Incidents Found</h3>
          <p className="text-xs max-w-sm mx-auto">
            No incidents matched your query. Upload a match video or load the demo incident to start tracking decisions.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredIncidents.map((inc) => {
            const isOffside = inc.ai_assessment.toLowerCase().includes('offside') && !inc.ai_assessment.toLowerCase().includes('onside');
            return (
              <div
                key={inc.id}
                className="bg-[#101F1A] border border-[#263A30] hover:border-[#C8FF3D]/40 rounded-xl overflow-hidden flex flex-col shadow-lg transition-all group"
              >
                {/* Preview Frame Header */}
                <div className="relative aspect-video bg-black overflow-hidden flex items-center justify-center">
                  {inc.preview_frame_path ? (
                    <img
                      src={inc.preview_frame_path}
                      alt={inc.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  ) : (
                    <div className="w-full h-full bg-[#08110F] flex items-center justify-center text-[#263A30]">
                      <PlayCircle className="w-12 h-12" />
                    </div>
                  )}

                  <div className="absolute top-2 left-2 flex items-center gap-1.5">
                    <span className="bg-[#08110F]/90 backdrop-blur-sm text-[10px] font-mono text-[#F2F7F3] px-2 py-0.5 rounded border border-[#263A30]">
                      Frame #{inc.frame_index} ({inc.timestamp_sec.toFixed(2)}s)
                    </span>
                  </div>

                  <div className="absolute top-2 right-2">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded shadow ${
                      isOffside ? 'bg-[#FF5D63] text-black' : 'bg-[#C8FF3D] text-black'
                    }`}>
                      {inc.ai_assessment}
                    </span>
                  </div>
                </div>

                {/* Card Content */}
                <div className="p-4 flex-1 flex flex-col justify-between gap-3 text-xs">
                  <div>
                    <h3 className="font-bold text-sm text-[#F2F7F3] mb-1 group-hover:text-[#C8FF3D] transition-colors">
                      {inc.title}
                    </h3>
                    <p className="text-[#9AAEA3] text-[11px] line-clamp-2 leading-relaxed">
                      {inc.description || 'AI decision investigation at selected kick point.'}
                    </p>
                  </div>

                  {/* Quantitative Metrics Bar */}
                  <div className="bg-[#08110F] p-2.5 rounded-lg border border-[#263A30] grid grid-cols-2 gap-2 text-[11px] font-mono">
                    <div>
                      <span className="text-[#9AAEA3] text-[9px] uppercase block">Margin</span>
                      <span className={`font-bold ${inc.margin_meters && inc.margin_meters > 0 ? 'text-[#FF5D63]' : 'text-[#C8FF3D]'}`}>
                        {inc.margin_meters !== null && inc.margin_meters !== undefined
                          ? `${inc.margin_meters > 0 ? '+' : ''}${inc.margin_meters.toFixed(2)}m`
                          : 'N/A'}
                      </span>
                    </div>
                    <div>
                      <span className="text-[#9AAEA3] text-[9px] uppercase block">Sensitivity</span>
                      <span className="text-[#FFB547] font-semibold">
                        {inc.uncertainty_metadata?.timing_sensitivity || 'Moderate'}
                      </span>
                    </div>
                  </div>

                  {/* Card Actions */}
                  <div className="flex items-center justify-between pt-2 border-t border-[#263A30]">
                    <div className="flex items-center gap-1.5">
                      <button
                        onClick={() => onOpenInStudio(inc)}
                        className="px-2.5 py-1.5 rounded bg-[#0B3D2E] hover:bg-[#142822] text-[#C8FF3D] font-medium flex items-center gap-1.5 transition-colors"
                      >
                        <PlayCircle className="w-3.5 h-3.5" />
                        <span>Studio</span>
                      </button>
                      <button
                        onClick={() => onOpenCounterfactual(inc)}
                        title="Open in Counterfactual Lab"
                        className="px-2 py-1.5 rounded bg-[#101F1A] hover:bg-[#142822] text-[#FFB547] border border-[#263A30] flex items-center gap-1"
                      >
                        <GitBranch className="w-3.5 h-3.5" />
                        <span>Replay</span>
                      </button>
                    </div>

                    <div className="flex items-center gap-1">
                      {onDeleteIncident && (
                        <button
                          onClick={async () => {
                            if (window.confirm('Delete this incident record?')) {
                              try {
                                await api.getIncident(inc.id); // check exists
                                const res = await fetch(`/api/incidents/${inc.id}`, { method: 'DELETE' });
                                if (res.ok) onDeleteIncident(inc.id);
                              } catch (err) {
                                console.error('Failed to delete incident:', err);
                              }
                            }
                          }}
                          title="Remove Incident"
                          className="p-1.5 rounded bg-[#08110F] hover:bg-[#FF5D63]/20 text-[#9AAEA3] hover:text-[#FF5D63] border border-[#263A30]"
                        >
                          <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                          </svg>
                        </button>
                      )}
                      <button
                        onClick={() => downloadReport(inc.id, 'html')}
                        title="Download Forensic Audit Report (HTML/Printable PDF)"
                        className="p-1.5 rounded bg-[#08110F] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#65BFFF] border border-[#263A30]"
                      >
                        <FileText className="w-3.5 h-3.5" />
                      </button>
                      <button
                        onClick={() => downloadReport(inc.id, 'csv')}
                        title="Download Structured CSV Scenarios"
                        className="p-1.5 rounded bg-[#08110F] hover:bg-[#142822] text-[#9AAEA3] hover:text-[#C8FF3D] border border-[#263A30]"
                      >
                        <FileSpreadsheet className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
