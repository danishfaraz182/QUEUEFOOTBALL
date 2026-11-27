import React, { useState, useEffect } from 'react';
import {
  ShieldCheck,
  CheckCircle,
  XCircle,
  HelpCircle,
  Video as VideoIcon,
  FileText,
  FileSpreadsheet,
  Clock,
  Send,
  UserCheck
} from 'lucide-react';
import { Incident, Review, Video } from '../types';
import { api } from '../services/api';

interface DecisionAuditProps {
  activeVideo: Video | null;
  selectedIncident: Incident | null;
  onUpdateIncident?: (inc: Incident) => void;
}

export const DecisionAudit: React.FC<DecisionAuditProps> = ({
  activeVideo,
  selectedIncident,
  onUpdateIncident
}) => {
  const [reviews, setReviews] = useState<Review[]>([]);
  const [reviewerName, setReviewerName] = useState('Chief VAR Reviewer');
  const [verdict, setVerdict] = useState<'Correct' | 'Incorrect' | 'Inconclusive' | 'More footage required'>('Correct');
  const [ruleRef, setRuleRef] = useState('IFAB Law 11.2 (Offside Position)');
  const [confidence, setConfidence] = useState<'High' | 'Medium' | 'Low'>('High');
  const [altInterpretation, setAltInterpretation] = useState('');
  const [notes, setNotes] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState(false);

  useEffect(() => {
    if (selectedIncident) {
      api.getReviews(selectedIncident.id)
        .then((data) => setReviews(data))
        .catch(() => setReviews([]));
    }
  }, [selectedIncident]);

  const handleSubmitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedIncident) return;

    setIsSubmitting(true);
    try {
      const created = await api.submitReview(selectedIncident.id, {
        reviewer_name: reviewerName,
        reviewer_verdict: verdict,
        rule_reference: ruleRef,
        reviewer_confidence: confidence,
        notes: notes,
        alternative_interpretation: altInterpretation || undefined,
      });

      setReviews([created, ...reviews]);
      setSuccessMsg(true);
      setTimeout(() => setSuccessMsg(false), 3500);

      const updatedInc = await api.getIncident(selectedIncident.id);
      if (onUpdateIncident) onUpdateIncident(updatedInc);
    } catch (err) {
      console.error('Error submitting review:', err);
    } finally {
      setIsSubmitting(false);
    }
  };

  const downloadReport = (format: 'html' | 'json' | 'csv') => {
    if (!selectedIncident) return;
    window.open(api.getIncidentReportUrl(selectedIncident.id, format), '_blank');
  };

  if (!selectedIncident) {
    return (
      <div className="flex-1 p-8 flex flex-col items-center justify-center text-center">
        <div className="w-16 h-16 rounded-2xl bg-[#101F1A] border border-[#263A30] flex items-center justify-center text-[#C8FF3D] mb-4 shadow-xl">
          <ShieldCheck className="w-8 h-8" />
        </div>
        <h2 className="text-xl font-bold text-[#F2F7F3] mb-2">Decision Audit & Human Review Portal</h2>
        <p className="text-sm text-[#9AAEA3] max-w-md mb-6 leading-relaxed">
          Please select an incident from the Match Studio or Incident Explorer to record an official referee verdict and download audit reports.
        </p>
      </div>
    );
  }

  const verdicts = [
    { id: 'Correct', label: 'Confirmed Correct', icon: CheckCircle, color: 'border-[#C8FF3D] text-[#C8FF3D] bg-[#0B3D2E]' },
    { id: 'Incorrect', label: 'Referee Error', icon: XCircle, color: 'border-[#FF5D63] text-[#FF5D63] bg-[#FF5D63]/10' },
    { id: 'Inconclusive', label: 'Inconclusive Evidence', icon: HelpCircle, color: 'border-[#FFB547] text-[#FFB547] bg-[#FFB547]/10' },
    { id: 'More footage required', label: 'More Footage Required', icon: VideoIcon, color: 'border-[#65BFFF] text-[#65BFFF] bg-[#65BFFF]/10' },
  ];

  return (
    <div className="flex-1 p-4 lg:p-6 max-w-6xl mx-auto w-full flex flex-col gap-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#263A30] pb-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[11px] font-mono uppercase bg-[#0B3D2E] text-[#C8FF3D] px-2 py-0.5 rounded border border-[#263A30]">
              IFAB Law Compliance
            </span>
            <span className="text-[#9AAEA3] text-xs">Incident #{selectedIncident.id.slice(0, 8)}</span>
          </div>
          <h1 className="text-xl font-bold text-[#F2F7F3]">Official Human Referee Decision Audit</h1>
        </div>

        {/* Export Actions */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => downloadReport('html')}
            className="px-3 py-1.5 rounded-lg bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-sm"
          >
            <FileText className="w-3.5 h-3.5 text-[#C8FF3D]" />
            <span>Printable HTML/PDF Report</span>
          </button>
          <button
            onClick={() => downloadReport('csv')}
            className="px-3 py-1.5 rounded-lg bg-[#101F1A] hover:bg-[#142822] text-[#F2F7F3] border border-[#263A30] text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-sm"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-[#65BFFF]" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {/* Grid: Audit Form vs Incident Context & History */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Form Column (7 cols) */}
        <div className="lg:col-span-7 bg-[#101F1A] border border-[#263A30] rounded-xl p-5 shadow-xl text-xs flex flex-col gap-4">
          <h3 className="font-bold text-sm text-[#F2F7F3] border-b border-[#263A30] pb-2 flex items-center gap-2">
            <UserCheck className="w-4 h-4 text-[#C8FF3D]" />
            <span>Record Authorized Review Verdict</span>
          </h3>

          {successMsg && (
            <div className="bg-[#0B3D2E] border border-[#C8FF3D]/50 text-[#C8FF3D] p-3 rounded-lg flex items-center gap-2 font-medium">
              <CheckCircle className="w-4 h-4" />
              <span>Verdict recorded successfully in immutable audit log.</span>
            </div>
          )}

          <form onSubmit={handleSubmitReview} className="space-y-4">
            {/* Reviewer Name */}
            <div>
              <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-1">Reviewer Identity</label>
              <input
                type="text"
                value={reviewerName}
                onChange={(e) => setReviewerName(e.target.value)}
                required
                className="w-full bg-[#08110F] border border-[#263A30] rounded-lg px-3 py-2 text-xs text-[#F2F7F3] focus:border-[#C8FF3D] focus:outline-none"
              />
            </div>

            {/* Verdict Selection Cards */}
            <div>
              <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-2">Reviewer Verdict</label>
              <div className="grid grid-cols-2 gap-2">
                {verdicts.map((v) => {
                  const Icon = v.icon;
                  const isSelected = verdict === v.id;
                  return (
                    <button
                      type="button"
                      key={v.id}
                      onClick={() => setVerdict(v.id as any)}
                      className={`p-2.5 rounded-lg border text-left flex items-center gap-2.5 transition-all ${
                        isSelected
                          ? `${v.color} shadow-sm font-bold`
                          : 'bg-[#08110F] border-[#263A30] text-[#9AAEA3] hover:text-[#F2F7F3]'
                      }`}
                    >
                      <Icon className="w-4 h-4 shrink-0" />
                      <span className="text-xs">{v.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Applicable Law & Confidence */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-1">Applicable IFAB Law</label>
                <select
                  value={ruleRef}
                  onChange={(e) => setRuleRef(e.target.value)}
                  className="w-full bg-[#08110F] border border-[#263A30] rounded-lg px-3 py-2 text-xs text-[#F2F7F3] focus:border-[#C8FF3D] focus:outline-none"
                >
                  <option value="IFAB Law 11.1 (Offside Position)">Law 11.1 - Offside Position</option>
                  <option value="IFAB Law 11.2 (Offside Offence)">Law 11.2 - Offside Offence</option>
                  <option value="IFAB Law 12.1 (Direct Free Kick / Foul)">Law 12.1 - Direct Free Kick Foul</option>
                  <option value="IFAB Law 12.1 (Handling the Ball)">Law 12.1 - Handling the Ball</option>
                </select>
              </div>

              <div>
                <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-1">Reviewer Confidence</label>
                <select
                  value={confidence}
                  onChange={(e) => setConfidence(e.target.value as any)}
                  className="w-full bg-[#08110F] border border-[#263A30] rounded-lg px-3 py-2 text-xs text-[#F2F7F3] focus:border-[#C8FF3D] focus:outline-none"
                >
                  <option value="High">High Confidence</option>
                  <option value="Medium">Medium Confidence</option>
                  <option value="Low">Low (Marginal/Ambiguous)</option>
                </select>
              </div>
            </div>

            {/* Alternative Interpretation */}
            <div>
              <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-1">
                Alternative Interpretation (Counter-arguments)
              </label>
              <input
                type="text"
                placeholder="e.g. Attacker arm was past line but legal boot was onside"
                value={altInterpretation}
                onChange={(e) => setAltInterpretation(e.target.value)}
                className="w-full bg-[#08110F] border border-[#263A30] rounded-lg px-3 py-2 text-xs text-[#F2F7F3] placeholder-[#9AAEA3] focus:border-[#C8FF3D] focus:outline-none"
              />
            </div>

            {/* Notes */}
            <div>
              <label className="text-[#9AAEA3] text-[11px] font-semibold block mb-1">
                Official Review Notes & Forensic Reasoning
              </label>
              <textarea
                rows={3}
                placeholder="Document frame-by-frame evidence, angle limitations, and rationale..."
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="w-full bg-[#08110F] border border-[#263A30] rounded-lg p-3 text-xs text-[#F2F7F3] placeholder-[#9AAEA3] focus:border-[#C8FF3D] focus:outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-2.5 rounded-lg bg-[#C8FF3D] hover:bg-[#b5eb32] text-[#08110F] font-bold text-xs flex items-center justify-center gap-2 shadow transition-colors"
            >
              <Send className="w-4 h-4" />
              <span>{isSubmitting ? 'Recording Audit...' : 'Submit Official Verdict'}</span>
            </button>
          </form>
        </div>

        {/* Context & Audit Trail Column */}
        <div className="lg:col-span-5 flex flex-col gap-4">
          <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-4 shadow-lg text-xs">
            <h4 className="font-bold text-sm text-[#F2F7F3] mb-2 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-[#65BFFF]" />
              <span>Original AI Finding (Preserved)</span>
            </h4>
            <div className="bg-[#08110F] p-3 rounded-lg border border-[#263A30] space-y-2">
              <div className="flex justify-between">
                <span className="text-[#9AAEA3]">Video Source:</span>
                <strong className="text-[#F2F7F3] font-mono">{activeVideo?.original_filename || 'Incident Video'}</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-[#9AAEA3]">Preliminary AI Finding:</span>
                <strong className="text-[#C8FF3D]">{selectedIncident.ai_assessment}</strong>
              </div>
              <div className="flex justify-between">
                <span className="text-[#9AAEA3]">Calculated Margin:</span>
                <strong className="font-mono text-[#F2F7F3]">
                  {selectedIncident.margin_meters != null ? `${selectedIncident.margin_meters > 0 ? '+' : ''}${selectedIncident.margin_meters.toFixed(3)}m` : 'N/A'}
                </strong>
              </div>
              <div className="flex justify-between">
                <span className="text-[#9AAEA3]">Uncertainty Band:</span>
                <strong className="text-[#FFB547]">±{selectedIncident.uncertainty_metadata?.uncertainty_radius_m || 0.18}m</strong>
              </div>
            </div>
            <p className="text-[10px] text-[#9AAEA3] mt-2 italic">
              Note: RefVision AI keeps human referee decisions separate from algorithm predictions.
              The original computer-vision measurements are never overwritten.
            </p>
          </div>

          <div className="bg-[#101F1A] border border-[#263A30] rounded-xl p-4 shadow-lg text-xs flex-1 flex flex-col">
            <h4 className="font-bold text-sm text-[#F2F7F3] mb-3 flex items-center justify-between border-b border-[#263A30] pb-2">
              <span>Chronological Audit History</span>
              <span className="text-[10px] font-mono text-[#9AAEA3]">{reviews.length} Verdicts</span>
            </h4>

            {reviews.length === 0 ? (
              <div className="text-center py-6 text-[#9AAEA3]">
                <Clock className="w-8 h-8 text-[#263A30] mx-auto mb-2" />
                <p>No human referee reviews recorded yet for this incident.</p>
              </div>
            ) : (
              <div className="space-y-3 overflow-y-auto max-h-[360px] pr-1">
                {reviews.map((rev) => (
                  <div key={rev.id} className="bg-[#08110F] p-3 rounded-lg border border-[#263A30] space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-[#F2F7F3]">{rev.reviewer_name}</span>
                      <span className="text-[10px] text-[#9AAEA3]">
                        {new Date(rev.created_at).toLocaleDateString()}
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      <span className="bg-[#0B3D2E] text-[#C8FF3D] border border-[#C8FF3D]/40 px-2 py-0.5 rounded text-[10px] font-bold">
                        {rev.reviewer_verdict}
                      </span>
                      <span className="text-[10px] text-[#9AAEA3]">{rev.rule_reference}</span>
                      <span className="text-[10px] text-[#FFB547] ml-auto">({rev.reviewer_confidence} Conf)</span>
                    </div>

                    {rev.notes && (
                      <p className="text-[11px] text-[#9AAEA3] mt-1 bg-[#101F1A] p-2 rounded border border-[#263A30]">
                        "{rev.notes}"
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
