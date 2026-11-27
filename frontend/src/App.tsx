import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Navbar } from './components/Navbar';
import { MatchStudio } from './pages/MatchStudio';
import { IncidentExplorer } from './pages/IncidentExplorer';
import { CounterfactualLab } from './pages/CounterfactualLab';
import { DecisionAudit } from './pages/DecisionAudit';
import { ModelEvaluation } from './pages/ModelEvaluation';
import { ProjectInfo } from './pages/ProjectInfo';
import { Video, Incident } from './types';
import { api } from './services/api';

export function App() {
  const [currentTab, setCurrentTab] = useState<string>('studio');
  const [activeVideo, setActiveVideo] = useState<Video | null>(null);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadIncidentsForVideo = useCallback(async (videoId: string) => {
    try {
      const incs = await api.getVideoIncidents(videoId);
      setIncidents(incs);
      if (incs.length > 0) {
        setSelectedIncident(incs[0]);
      } else {
        const allIncs = await api.getIncidents();
        setIncidents(allIncs);
        if (allIncs.length > 0) {
          setSelectedIncident(allIncs[0]);
        }
      }
    } catch (err) {
      console.error('Failed to load video incidents:', err);
    }
  }, []);

  const loadVideosAndInitialData = useCallback(async () => {
    try {
      let vids = await api.getVideos();
      if (vids.length === 0) {
        const demo = await api.loadDemoVideo();
        vids = [demo];
      }
      if (vids.length > 0) {
        setActiveVideo(vids[0]);
        loadIncidentsForVideo(vids[0].id);
      }
    } catch (err) {
      console.error('Failed to load initial video data:', err);
    }
  }, [loadIncidentsForVideo]);

  // Initial load
  useEffect(() => {
    loadVideosAndInitialData();
  }, [loadVideosAndInitialData]);

  // Poll processing progress if active video is processing
  useEffect(() => {
    if (!activeVideo || activeVideo.processing_status !== 'processing') {
      return;
    }

    const interval = setInterval(async () => {
      try {
        const status = await api.getVideoStatus(activeVideo.id);
        if (status.processing_status !== 'processing') {
          setIsProcessing(false);
          clearInterval(interval);
          const refreshed = await api.getVideo(activeVideo.id);
          setActiveVideo(refreshed);
          loadIncidentsForVideo(activeVideo.id);
        } else {
          setActiveVideo((prev) => (prev ? { ...prev, progress_pct: status.progress_pct } : null));
        }
      } catch (err) {
        console.error('Polling error:', err);
      }
    }, 1500);

    return () => clearInterval(interval);
  }, [activeVideo?.id, activeVideo?.processing_status, loadIncidentsForVideo]);

  // Video Upload Handlers
  const handleUploadClick = () => {
    if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      setIsProcessing(true);
      const uploaded = await api.uploadVideo(file, true);
      setActiveVideo(uploaded);
      setCurrentTab('studio');
      loadIncidentsForVideo(uploaded.id);
    } catch (err: any) {
      alert(`Upload failed: ${err.message}`);
      setIsProcessing(false);
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleLoadDemoClick = async () => {
    try {
      setIsProcessing(true);
      const demo = await api.loadDemoVideo();
      setActiveVideo(demo);
      loadIncidentsForVideo(demo.id);
      setCurrentTab('studio');
    } catch (err: any) {
      alert(`Failed to load demo: ${err.message}`);
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#08110F] text-[#F2F7F3] flex flex-col font-sans selection:bg-[#C8FF3D] selection:text-[#08110F]">
      <input
        ref={fileInputRef}
        type="file"
        accept="video/mp4,video/quicktime,video/x-msvideo,video/webm"
        className="hidden"
        onChange={handleFileChange}
      />

      <Navbar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        activeVideo={activeVideo}
        onUploadClick={handleUploadClick}
        onLoadDemoClick={handleLoadDemoClick}
        isProcessing={isProcessing}
      />

      <main className="flex-1 flex flex-col">
        {currentTab === 'studio' && (
          <MatchStudio
            activeVideo={activeVideo}
            setActiveVideo={setActiveVideo}
            incidents={incidents}
            setIncidents={setIncidents}
            selectedIncident={selectedIncident}
            setSelectedIncident={setSelectedIncident}
            onOpenCounterfactual={(inc) => {
              setSelectedIncident(inc);
              setCurrentTab('counterfactual');
            }}
            onOpenAudit={(inc) => {
              setSelectedIncident(inc);
              setCurrentTab('audit');
            }}
          />
        )}

        {currentTab === 'explorer' && (
          <IncidentExplorer
            incidents={incidents}
            onOpenInStudio={(inc) => {
              setSelectedIncident(inc);
              setCurrentTab('studio');
            }}
            onOpenCounterfactual={(inc) => {
              setSelectedIncident(inc);
              setCurrentTab('counterfactual');
            }}
            onDeleteIncident={(id) => {
              setIncidents((prev) => prev.filter((i) => i.id !== id));
              if (selectedIncident?.id === id) {
                setSelectedIncident(null);
              }
            }}
          />
        )}

        {currentTab === 'counterfactual' && (
          <CounterfactualLab
            activeVideo={activeVideo}
            selectedIncident={selectedIncident}
            onOpenAudit={(inc) => {
              setSelectedIncident(inc);
              setCurrentTab('audit');
            }}
          />
        )}

        {currentTab === 'audit' && (
          <DecisionAudit
            activeVideo={activeVideo}
            selectedIncident={selectedIncident}
            onUpdateIncident={(updated) => {
              setSelectedIncident(updated);
              setIncidents((prev) => prev.map((item) => (item.id === updated.id ? updated : item)));
            }}
          />
        )}

        {currentTab === 'evaluation' && <ModelEvaluation />}

        {currentTab === 'info' && <ProjectInfo />}
      </main>
    </div>
  );
}

export default App;
