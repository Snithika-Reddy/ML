import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  Settings,
  Server,
  Cpu,
  Globe,
  Sliders,
  CheckCircle2,
  RefreshCw,
  RotateCcw,
  Save,
  Sparkles,
  Zap
} from 'lucide-react';
import { api, getBaseUrl } from '../services/api';
import type { AppSettings, SupportedLanguageCode } from '../types';
import { useToast } from '../components/Toast';

export const SettingsPage: React.FC = () => {
  const { toast } = useToast();
  const [backendUrl, setBackendUrl] = useState<string>('');
  const [testingConnection, setTestingConnection] = useState<boolean>(false);
  const [connectionStatus, setConnectionStatus] = useState<{ status: 'idle' | 'success' | 'failed'; latency?: number; msg?: string }>({ status: 'idle' });

  const [devicePreference, setDevicePreference] = useState<'auto' | 'cuda' | 'cpu'>('auto');
  const [defaultLanguage, setDefaultLanguage] = useState<SupportedLanguageCode>('te');
  const [confidenceThreshold, setConfidenceThreshold] = useState<number>(75);
  const [autoDeskew, setAutoDeskew] = useState<boolean>(true);
  const [enableAnimations, setEnableAnimations] = useState<boolean>(true);
  const [defaultExportFormat, setDefaultExportFormat] = useState<'txt' | 'json' | 'csv'>('txt');

  useEffect(() => {
    const savedUrl = localStorage.getItem('indicvision_backend_url') || 'http://127.0.0.1:8000';
    setBackendUrl(savedUrl);

    const savedDevice = localStorage.getItem('indicvision_device_pref') as any;
    if (savedDevice) setDevicePreference(savedDevice);

    const savedLang = localStorage.getItem('indicvision_default_lang') as any;
    if (savedLang) setDefaultLanguage(savedLang);

    const savedThresh = localStorage.getItem('indicvision_conf_threshold');
    if (savedThresh) setConfidenceThreshold(Number(savedThresh));

    const savedDeskew = localStorage.getItem('indicvision_auto_deskew');
    if (savedDeskew !== null) setAutoDeskew(savedDeskew === 'true');

    const savedAnim = localStorage.getItem('indicvision_enable_anim');
    if (savedAnim !== null) setEnableAnimations(savedAnim === 'true');

    const savedExport = localStorage.getItem('indicvision_export_format') as any;
    if (savedExport) setDefaultExportFormat(savedExport);
  }, []);

  const handleTestConnection = async () => {
    setTestingConnection(true);
    setConnectionStatus({ status: 'idle' });
    const t0 = performance.now();

    try {
      localStorage.setItem('indicvision_backend_url', backendUrl);
      const health = await api.getHealth();
      const t1 = performance.now();
      const latency = Math.round(t1 - t0);

      if (health.status === 'healthy') {
        setConnectionStatus({
          status: 'success',
          latency,
          msg: `Connected to ${health.app_name} (${health.runtime.device_name})`,
        });
        toast({ title: 'Connection verified', description: `Backend latency: ${latency}ms`, type: 'success' });
      } else {
        setConnectionStatus({
          status: 'failed',
          msg: 'Server returned offline status.',
        });
        toast({ title: 'Connection issue', description: 'Server responded with offline state.', type: 'warning' });
      }
    } catch (err: any) {
      setConnectionStatus({
        status: 'failed',
        msg: err.message || 'Could not connect to specified endpoint.',
      });
      toast({ title: 'Connection failed', description: 'Could not reach backend URL.', type: 'error' });
    } finally {
      setTestingConnection(false);
    }
  };

  const handleSaveSettings = () => {
    localStorage.setItem('indicvision_backend_url', backendUrl);
    localStorage.setItem('indicvision_device_pref', devicePreference);
    localStorage.setItem('indicvision_default_lang', defaultLanguage);
    localStorage.setItem('indicvision_conf_threshold', String(confidenceThreshold));
    localStorage.setItem('indicvision_auto_deskew', String(autoDeskew));
    localStorage.setItem('indicvision_enable_anim', String(enableAnimations));
    localStorage.setItem('indicvision_export_format', defaultExportFormat);

    toast({ title: 'Settings saved', description: 'Application preferences updated successfully.', type: 'success' });
  };

  const handleResetDefaults = () => {
    setBackendUrl('http://127.0.0.1:8000');
    setDevicePreference('auto');
    setDefaultLanguage('te');
    setConfidenceThreshold(75);
    setAutoDeskew(true);
    setEnableAnimations(true);
    setDefaultExportFormat('txt');

    localStorage.removeItem('indicvision_backend_url');
    localStorage.removeItem('indicvision_device_pref');
    localStorage.removeItem('indicvision_default_lang');
    localStorage.removeItem('indicvision_conf_threshold');
    localStorage.removeItem('indicvision_auto_deskew');
    localStorage.removeItem('indicvision_enable_anim');
    localStorage.removeItem('indicvision_export_format');

    toast({ title: 'Reset to defaults', description: 'Standard research configuration restored.', type: 'info' });
  };

  return (
    <div className="space-y-6 pb-12 max-w-4xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <Settings className="w-6 h-6 text-cyan-400" />
            <span>Platform Settings & Backend Configuration</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Configure backend API connectivity, hardware acceleration preferences, and default inference parameters
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleResetDefaults}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset Defaults</span>
          </button>
          <button
            onClick={handleSaveSettings}
            className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold shadow-md shadow-cyan-600/20 transition-colors cursor-pointer"
          >
            <Save className="w-3.5 h-3.5" />
            <span>Save Settings</span>
          </button>
        </div>
      </div>

      {/* Backend Server Configuration */}
      <div className="p-6 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
        <div className="flex items-center gap-2 text-sm font-bold text-white">
          <Server className="w-4 h-4 text-cyan-400" />
          <span>Backend API Endpoint</span>
        </div>
        <p className="text-xs text-slate-400">
          The base URL of the FastAPI IndicVision server. Changes are persisted locally across browser sessions.
        </p>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
          <input
            type="text"
            value={backendUrl}
            onChange={(e) => setBackendUrl(e.target.value)}
            placeholder="http://127.0.0.1:8000"
            className="flex-1 px-3.5 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-200 font-mono focus:outline-none focus:border-cyan-500"
          />
          <button
            onClick={handleTestConnection}
            disabled={testingConnection}
            className="flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 transition-colors disabled:opacity-50 cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${testingConnection ? 'animate-spin text-cyan-400' : ''}`} />
            <span>Test Connection</span>
          </button>
        </div>

        {connectionStatus.status !== 'idle' && (
          <div
            className={`p-3 rounded-lg text-xs flex items-center justify-between ${
              connectionStatus.status === 'success'
                ? 'bg-emerald-950/60 border border-emerald-800/60 text-emerald-300'
                : 'bg-rose-950/60 border border-rose-800/60 text-rose-300'
            }`}
          >
            <span>{connectionStatus.msg}</span>
            {connectionStatus.latency && (
              <span className="font-mono text-[11px] font-bold">{connectionStatus.latency} ms</span>
            )}
          </div>
        )}
      </div>

      {/* Inference & Hardware Preferences */}
      <div className="p-6 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-5">
        <div className="flex items-center gap-2 text-sm font-bold text-white">
          <Cpu className="w-4 h-4 text-indigo-400" />
          <span>Inference & Recognition Preferences</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-5 text-xs">
          {/* Device Selection */}
          <div className="space-y-1.5">
            <label className="text-slate-300 font-semibold block">Device Preference:</label>
            <select
              value={devicePreference}
              onChange={(e) => setDevicePreference(e.target.value as any)}
              className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="auto">Auto (CUDA if available, else CPU)</option>
              <option value="cuda">CUDA GPU Forced</option>
              <option value="cpu">CPU Engine Only</option>
            </select>
          </div>

          {/* Default Language */}
          <div className="space-y-1.5">
            <label className="text-slate-300 font-semibold block">Default Workspace Language:</label>
            <select
              value={defaultLanguage}
              onChange={(e) => setDefaultLanguage(e.target.value as any)}
              className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="te">Telugu (తెలుగు)</option>
              <option value="hi">Hindi (हिन्दी)</option>
              <option value="ta">Tamil (தமிழ்)</option>
              <option value="kn">Kannada (ಕನ್ನಡ)</option>
              <option value="ml">Malayalam (മലയാളം)</option>
            </select>
          </div>

          {/* Confidence Filter Slider */}
          <div className="space-y-1.5">
            <div className="flex justify-between text-slate-300">
              <span className="font-semibold">Confidence Threshold:</span>
              <span className="font-mono text-cyan-400">{confidenceThreshold}%</span>
            </div>
            <input
              type="range"
              min={50}
              max={95}
              value={confidenceThreshold}
              onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
              className="w-full accent-cyan-500 cursor-pointer"
            />
          </div>

          {/* Export Format */}
          <div className="space-y-1.5">
            <label className="text-slate-300 font-semibold block">Default Export Format:</label>
            <select
              value={defaultExportFormat}
              onChange={(e) => setDefaultExportFormat(e.target.value as any)}
              className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="txt">Plain Text (.txt)</option>
              <option value="json">Structured JSON (.json)</option>
              <option value="csv">Tabular Regions (.csv)</option>
            </select>
          </div>
        </div>

        {/* Toggles */}
        <div className="pt-2 border-t border-slate-850 space-y-3 text-xs">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={autoDeskew}
              onChange={(e) => setAutoDeskew(e.target.checked)}
              className="rounded bg-slate-900 border-slate-700 text-cyan-500 focus:ring-0 cursor-pointer"
            />
            <span className="text-slate-300">
              Automatic document deskewing (applies Radon / Hough angle correction during preprocessing)
            </span>
          </label>

          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={enableAnimations}
              onChange={(e) => setEnableAnimations(e.target.checked)}
              className="rounded bg-slate-900 border-slate-700 text-cyan-500 focus:ring-0 cursor-pointer"
            />
            <span className="text-slate-300">
              Enable smooth Framer Motion page transitions and hover effects
            </span>
          </label>
        </div>
      </div>
    </div>
  );
};
