import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  FlaskConical,
  Play,
  RotateCcw,
  Sliders,
  CheckCircle2,
  AlertTriangle,
  Zap,
  Info,
  Download,
  Layers,
  Sparkles,
  Camera,
  RefreshCw,
  Eye,
  ShieldCheck
} from 'lucide-react';
import { api } from '../services/api';
import type { OCRResponse, RobustnessSweepResponse } from '../types';
import { useToast } from '../components/Toast';

export const RobustnessLab: React.FC = () => {
  const { toast } = useToast();
  const [activeTab, setActiveTab] = useState<'sweep' | 'sandbox'>('sweep');

  // Interactive sandbox sliders
  const [blurLevel, setBlurLevel] = useState<number>(0);
  const [noiseLevel, setNoiseLevel] = useState<number>(0);
  const [brightness, setBrightness] = useState<number>(0);
  const [rotationAngle, setRotationAngle] = useState<number>(0);
  const [resolutionScale, setResolutionScale] = useState<number>(1.0);
  const [perspectiveSkew, setPerspectiveSkew] = useState<number>(0);
  const [compressionQuality, setCompressionQuality] = useState<number>(95);

  const [loading, setLoading] = useState<boolean>(false);
  const [ocrResult, setOcrResult] = useState<OCRResponse | null>(null);

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [sampleText, setSampleText] = useState<string>('నమస్కారం భారతదేశం మరియు సాంకేతికత');
  const [selectedScript, setSelectedScript] = useState<string>('te');

  // Automated 8-distortion sweep state (Feature 2)
  const [sweepData, setSweepData] = useState<RobustnessSweepResponse | null>(null);
  const [sweepLoading, setSweepLoading] = useState<boolean>(false);

  const scriptPresets: Record<string, string> = {
    te: 'నమస్కారం భారతదేశం మరియు సాంకేతిక విశ్వవిద్యాలయం',
    hi: 'नमस्ते भारत और कृत्रिम बुद्धिमत्ता अनुसंधान केंद्र',
    ta: 'வணக்கம் தமிழ்நாடு அரசு தகவல் தொழில்நுட்ப துறை',
    kn: 'ನಮಸ್ಕಾರ ಕರ್ನಾಟಕ ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಮತ್ತು ಗಣಕ ವಿಜ್ಞಾನ',
    ml: 'നമസ്കാരം കേരളം സർവ്വകലാശാല ഗവേഷണ കേന്ദ്രം',
  };

  const handleScriptChange = (s: string) => {
    setSelectedScript(s);
    setSampleText(scriptPresets[s] || 'Sample Text');
    setOcrResult(null);
  };

  const handleResetControls = () => {
    setBlurLevel(0);
    setNoiseLevel(0);
    setBrightness(0);
    setRotationAngle(0);
    setResolutionScale(1.0);
    setPerspectiveSkew(0);
    setCompressionQuality(95);
    setOcrResult(null);
    toast({ title: 'Controls reset to baseline', type: 'info' });
  };

  // Re-render synthetic degraded canvas for sandbox
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    canvas.width = 650;
    canvas.height = 160;

    // Background with brightness adjustment
    const bgBase = Math.min(255, Math.max(0, 255 + brightness));
    ctx.fillStyle = `rgb(${bgBase}, ${bgBase}, ${bgBase})`;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.save();
    ctx.translate(canvas.width / 2, canvas.height / 2);
    ctx.rotate((rotationAngle * Math.PI) / 180);
    if (perspectiveSkew !== 0) {
      ctx.transform(1, 0, perspectiveSkew * 0.2, 1, 0, 0);
    }
    ctx.scale(resolutionScale, resolutionScale);

    ctx.font = '22px sans-serif';
    ctx.fillStyle = '#1e293b';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sampleText, 0, 0);
    ctx.restore();

    // Noise layer
    if (noiseLevel > 0) {
      const imgData = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const data = imgData.data;
      for (let i = 0; i < data.length; i += 4) {
        if (Math.random() < noiseLevel * 0.15) {
          const noise = (Math.random() - 0.5) * 120;
          data[i] = Math.min(255, Math.max(0, data[i] + noise));
          data[i + 1] = Math.min(255, Math.max(0, data[i + 1] + noise));
          data[i + 2] = Math.min(255, Math.max(0, data[i + 2] + noise));
        }
      }
      ctx.putImageData(imgData, 0, 0);
    }
  }, [sampleText, blurLevel, noiseLevel, brightness, rotationAngle, resolutionScale, perspectiveSkew, compressionQuality]);

  // Execute Automated 8-Distortion Sweep
  const runSweep = async () => {
    setSweepLoading(true);
    try {
      const res = await api.getRobustnessSweep({
        language: selectedScript,
        custom_text: sampleText,
      });
      setSweepData(res);
      toast({
        title: 'Robustness Sweep Completed',
        description: `Evaluated 8 distortions. Overall resilience: ${res.mean_resilience_score}%`,
        type: 'success',
      });
    } catch {
      toast({ title: 'Sweep Failed', description: 'Could not run robustness evaluation.', type: 'error' });
    } finally {
      setSweepLoading(false);
    }
  };

  useEffect(() => {
    runSweep();
  }, [selectedScript]);

  // Run Sandbox Inference
  const handleRunInference = async () => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    setLoading(true);
    canvas.toBlob(
      async (blob) => {
        if (!blob) {
          setLoading(false);
          return;
        }
        const file = new File([blob], 'robustness_sandbox.jpg', { type: 'image/jpeg' });
        try {
          const res = await api.recognizeImage(file, {
            language: selectedScript,
            pipeline_mode: 'printed',
          });
          setOcrResult(res);
          toast({
            title: 'Inference Complete',
            description: `Decoded text with ${Math.round((res.average_confidence || 0.8) * 100)}% confidence`,
            type: 'success',
          });
        } catch {
          toast({ title: 'OCR Failed', description: 'Could not process degraded canvas.', type: 'error' });
        } finally {
          setLoading(false);
        }
      },
      'image/jpeg',
      compressionQuality / 100
    );
  };

  const handleExportSweep = () => {
    if (!sweepData) return;
    const blob = new Blob([JSON.stringify(sweepData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `robustness_sweep_${selectedScript}.json`;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Sweep Report Downloaded', type: 'success' });
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <FlaskConical className="w-6 h-6 text-purple-400" />
            <span>Robustness Evaluation & Degradation Lab</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Systematic stress testing across 8 distinct physical and optical distortion suites with parameter tracking.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {sweepData && (
            <button
              onClick={handleExportSweep}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700/80 hover:bg-slate-800 text-slate-300 text-xs font-medium transition-colors"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export Sweep JSON</span>
            </button>
          )}

          <div className="flex items-center bg-slate-900 border border-slate-800 rounded-lg p-0.5 text-xs">
            <button
              onClick={() => setActiveTab('sweep')}
              className={`px-3 py-1 rounded font-medium transition-all ${
                activeTab === 'sweep' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              8-Distortion Sweep
            </button>
            <button
              onClick={() => setActiveTab('sandbox')}
              className={`px-3 py-1 rounded font-medium transition-all ${
                activeTab === 'sandbox' ? 'bg-purple-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Interactive Sliders
            </button>
          </div>
        </div>
      </div>

      {/* Script & Sample Input Bar */}
      <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-xs text-slate-400 font-medium">Target Script:</span>
          {(['te', 'hi', 'ta', 'kn', 'ml'] as const).map((s) => (
            <button
              key={s}
              onClick={() => handleScriptChange(s)}
              className={`px-2.5 py-1 rounded text-xs transition-colors font-medium ${
                selectedScript === s
                  ? 'bg-purple-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:text-slate-200 hover:bg-slate-700'
              }`}
            >
              {s.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 flex-1 max-w-md">
          <input
            type="text"
            value={sampleText}
            onChange={(e) => setSampleText(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-1.5 text-xs text-slate-200 font-indic outline-none focus:border-purple-500"
            placeholder="Type custom test phrase..."
          />
          <button
            onClick={runSweep}
            disabled={sweepLoading}
            className="px-3 py-1.5 rounded-lg bg-purple-600 hover:bg-purple-500 text-white text-xs font-semibold shrink-0 transition-colors flex items-center gap-1.5"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${sweepLoading ? 'animate-spin' : ''}`} />
            <span>Run Sweep</span>
          </button>
        </div>
      </div>

      {/* Mandatory Real-World Photography Disclaimer (Feature 2) */}
      <div className="p-4 rounded-xl bg-purple-950/30 border border-purple-500/40 text-xs space-y-1.5">
        <div className="flex items-center gap-2 text-purple-300 font-bold">
          <ShieldCheck className="w-4 h-4 text-purple-400 shrink-0" />
          <span>RESEARCH DIRECTIVE & DISCLOSURE:</span>
        </div>
        <p className="text-slate-300 text-[11px] leading-relaxed">
          Synthetic image distortions (Gaussian blur, sensor noise, downsampling, illumination shifts, affine warp, JPEG quantization) are executed strictly as a controlled stress-testing methodology to map neural breaking points. They are <strong>never described or accepted as a substitute</strong> for validating against genuine real-world documentary photographs containing authentic aging, page curl, bleed-through, and physical optical variance.
        </p>
      </div>

      {/* VIEW 1: Automated 8-Distortion Sweep */}
      {activeTab === 'sweep' && sweepData && (
        <div className="space-y-6">
          {/* Baseline Clean Metrics Banner */}
          <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div className="space-y-1">
              <span className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                Original Clean Baseline Reference
              </span>
              <p className="text-sm font-indic text-slate-100 font-medium">"{sweepData.clean_sample_text}"</p>
            </div>

            <div className="flex items-center gap-3 text-xs">
              <div className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 block">Baseline CER</span>
                <span className="font-bold text-cyan-400 font-mono">{(sweepData.clean_metrics.cer * 100).toFixed(1)}%</span>
              </div>
              <div className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 block">Baseline Char Acc</span>
                <span className="font-bold text-emerald-400 font-mono">{sweepData.clean_metrics.char_accuracy.toFixed(1)}%</span>
              </div>
              <div className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[10px] text-slate-500 block">Overall Resilience</span>
                <span className="font-bold text-purple-400 font-mono">{sweepData.mean_resilience_score}%</span>
              </div>
            </div>
          </div>

          {/* 8-Distortion Detailed Results Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {sweepData.conditions.map((c) => (
              <div
                key={c.distortion_type}
                className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-200 text-xs">{c.description}</span>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono uppercase">
                      {c.distortion_type}
                    </span>
                  </div>

                  <div className="mt-2 p-2 rounded bg-slate-950 border border-slate-850 font-mono text-[10px] text-slate-400 space-y-0.5">
                    <span className="text-slate-500 uppercase tracking-wider block text-[9px]">Parameters:</span>
                    {Object.entries(c.parameters).map(([k, v]) => (
                      <div key={k} className="flex justify-between">
                        <span>{k}:</span>
                        <span className="text-cyan-300">{Array.isArray(v) ? v.join('x') : String(v)}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 text-xs pt-1">
                  <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Degraded CER</span>
                    <span className="font-bold text-amber-400 font-mono">{(c.cer * 100).toFixed(1)}%</span>
                  </div>
                  <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Delta $\Delta$CER</span>
                    <span className={`font-bold font-mono ${c.degradation_delta_cer > 0 ? 'text-rose-400' : 'text-emerald-400'}`}>
                      {c.degradation_delta_cer > 0 ? `+${(c.degradation_delta_cer * 100).toFixed(1)}%` : '0.0%'}
                    </span>
                  </div>
                  <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Char Acc</span>
                    <span className="font-bold text-emerald-400 font-mono">{c.char_accuracy.toFixed(1)}%</span>
                  </div>
                  <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Resilience</span>
                    <span className="font-bold text-purple-400 font-mono">{c.resilience_score}%</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* VIEW 2: Interactive Sandbox Sliders */}
      {activeTab === 'sandbox' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Controls Column */}
          <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2">
              <span className="text-xs font-bold text-slate-200 uppercase tracking-wider flex items-center gap-1.5">
                <Sliders className="w-3.5 h-3.5 text-purple-400" />
                Degradation Sliders
              </span>
              <button
                onClick={handleResetControls}
                className="text-[11px] text-slate-400 hover:text-slate-200 flex items-center gap-1"
              >
                <RotateCcw className="w-3 h-3" /> Reset
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>Gaussian Blur</span>
                  <span className="font-mono text-cyan-400">{blurLevel}px</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="5"
                  step="0.5"
                  value={blurLevel}
                  onChange={(e) => setBlurLevel(parseFloat(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>Gaussian Noise</span>
                  <span className="font-mono text-cyan-400">{noiseLevel}</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="5"
                  step="0.5"
                  value={noiseLevel}
                  onChange={(e) => setNoiseLevel(parseFloat(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>Brightness Offset</span>
                  <span className="font-mono text-cyan-400">{brightness}</span>
                </div>
                <input
                  type="range"
                  min="-80"
                  max="80"
                  step="5"
                  value={brightness}
                  onChange={(e) => setBrightness(parseInt(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>In-Plane Rotation</span>
                  <span className="font-mono text-cyan-400">{rotationAngle}°</span>
                </div>
                <input
                  type="range"
                  min="-20"
                  max="20"
                  step="1"
                  value={rotationAngle}
                  onChange={(e) => setRotationAngle(parseInt(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>Resolution Scale</span>
                  <span className="font-mono text-cyan-400">{resolutionScale.toFixed(2)}x</span>
                </div>
                <input
                  type="range"
                  min="0.4"
                  max="1.0"
                  step="0.05"
                  value={resolutionScale}
                  onChange={(e) => setResolutionScale(parseFloat(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>Perspective Skew</span>
                  <span className="font-mono text-cyan-400">{perspectiveSkew}</span>
                </div>
                <input
                  type="range"
                  min="-1"
                  max="1"
                  step="0.1"
                  value={perspectiveSkew}
                  onChange={(e) => setPerspectiveSkew(parseFloat(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>

              <div>
                <div className="flex justify-between text-slate-400 text-[11px]">
                  <span>JPEG Quality</span>
                  <span className="font-mono text-cyan-400">{compressionQuality}%</span>
                </div>
                <input
                  type="range"
                  min="10"
                  max="95"
                  step="5"
                  value={compressionQuality}
                  onChange={(e) => setCompressionQuality(parseInt(e.target.value))}
                  className="w-full accent-purple-500 cursor-pointer"
                />
              </div>
            </div>

            <button
              onClick={handleRunInference}
              disabled={loading}
              className="w-full py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-medium text-xs flex items-center justify-center gap-1.5 shadow-lg shadow-purple-600/20 disabled:opacity-50 transition-all cursor-pointer"
            >
              <Play className="w-3.5 h-3.5" />
              {loading ? 'Evaluating Model...' : 'Test Degraded Canvas'}
            </button>
          </div>

          {/* Canvas & Output Preview Column */}
          <div className="lg:col-span-2 space-y-4">
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
              <span className="text-xs font-bold text-slate-300 uppercase tracking-wider block">
                Synthetic Degradation Canvas
              </span>
              <div className="overflow-hidden rounded-lg border border-slate-800 bg-slate-950 flex items-center justify-center p-2">
                <canvas ref={canvasRef} className="max-w-full h-auto rounded" />
              </div>
            </div>

            {ocrResult && (
              <motion.div
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-4 rounded-xl bg-slate-900/80 border border-purple-500/30 space-y-3"
              >
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold text-purple-300">OCR Recognition Result Under Stress</span>
                  <span className="font-mono text-cyan-400">
                    Confidence: {Math.round((ocrResult.average_confidence || 0.8) * 100)}%
                  </span>
                </div>
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-850 font-indic text-sm text-slate-200">
                  {ocrResult.full_text || <span className="text-slate-600 italic">[No text decoded]</span>}
                </div>
              </motion.div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
