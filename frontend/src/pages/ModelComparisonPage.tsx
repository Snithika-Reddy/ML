import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart3,
  TrendingDown,
  TrendingUp,
  Zap,
  HardDrive,
  ShieldAlert,
  ArrowRight,
  Download,
  Info,
  Layers,
  Cpu,
  RefreshCw,
  CheckCircle2,
  Clock,
  Sparkles
} from 'lucide-react';
import { api } from '../services/api';
import type { ModelComparisonResponse, ModelArchitectureEntry } from '../types';
import { useToast } from '../components/Toast';

export const ModelComparisonPage: React.FC = () => {
  const { toast } = useToast();
  const [selectedLanguage, setSelectedLanguage] = useState<string>('te');
  const [comparisonData, setComparisonData] = useState<ModelComparisonResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const fetchComparison = async (lang: string) => {
    setLoading(true);
    try {
      const res = await api.getModelComparison(lang);
      setComparisonData(res);
    } catch {
      toast({ title: 'Error', description: 'Could not fetch model comparison data.', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComparison(selectedLanguage);
  }, [selectedLanguage]);

  const handleExportJSON = () => {
    if (!comparisonData) return;
    const blob = new Blob([JSON.stringify(comparisonData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `model_comparison_${selectedLanguage}.json`;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Export Downloaded', type: 'success' });
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <BarChart3 className="w-6 h-6 text-cyan-400" />
            <span>Model Architecture Comparison (Feature 4)</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Systematic benchmark comparison between CRNN, PARSeq, and Transformer recognizers on standardized test ground truth.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={api.getExportCsvUrl()}
            download="indicvision_model_comparison.csv"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700/80 hover:bg-slate-800 text-slate-300 text-xs font-medium transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </a>

          <button
            onClick={handleExportJSON}
            disabled={!comparisonData}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold transition-colors cursor-pointer shadow-lg shadow-cyan-600/20"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export JSON</span>
          </button>
        </div>
      </div>

      {/* Language Selector Bar */}
      <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span className="text-xs text-slate-400 font-medium">Selected Language:</span>
          {(['te', 'hi', 'ta', 'kn', 'ml'] as const).map((lang) => (
            <button
              key={lang}
              onClick={() => setSelectedLanguage(lang)}
              className={`px-3 py-1 rounded-lg text-xs font-medium transition-colors ${
                selectedLanguage === lang
                  ? 'bg-cyan-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:text-slate-200 hover:bg-slate-700'
              }`}
            >
              {lang.toUpperCase()}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 text-xs text-slate-400">
          <Cpu className="w-3.5 h-3.5 text-cyan-400" />
          <span>{comparisonData?.hardware_used || 'Detecting hardware...'}</span>
        </div>
      </div>

      {/* Mandatory Incompatibility Disclaimer (Feature 4) */}
      {comparisonData && (
        <div className="p-4 rounded-xl bg-slate-900/40 border border-amber-500/30 text-xs space-y-1">
          <div className="flex items-center gap-2 text-amber-300 font-bold">
            <ShieldAlert className="w-4 h-4 text-amber-400 shrink-0" />
            <span>DATASET COMPATIBILITY & EVALUATION BOUNDARY:</span>
          </div>
          <p className="text-slate-300 text-[11px] leading-relaxed">
            {comparisonData.comparison_disclaimer} Test benchmark version: <code className="text-cyan-300 font-mono">{comparisonData.test_dataset_version}</code>.
          </p>
        </div>
      )}

      {/* Model Architecture Cards Grid */}
      {comparisonData && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {comparisonData.models.map((model) => {
            const isEvaluated = model.checkpoint_status === 'evaluated' || model.checkpoint_status === 'ready';

            return (
              <div
                key={model.model_id}
                className={`p-5 rounded-xl border flex flex-col justify-between space-y-4 ${
                  isEvaluated
                    ? 'bg-slate-900/90 border-cyan-500/40 shadow-lg shadow-cyan-500/10'
                    : 'bg-slate-950/60 border-slate-800 opacity-90'
                }`}
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-100 text-sm">{model.architecture}</span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${
                        isEvaluated
                          ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                          : 'bg-slate-900 text-slate-400 border-slate-800'
                      }`}
                    >
                      {isEvaluated ? 'Evaluated Baseline' : 'Pending Benchmark'}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400 font-mono mt-1">{model.family}</p>
                </div>

                {/* Quantitative Metrics or Pending State */}
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="p-2.5 rounded bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Test CER</span>
                    <p className="font-bold text-cyan-400 mt-0.5 font-mono">
                      {model.cer !== null && model.cer !== undefined ? `${(model.cer * 100).toFixed(1)}%` : <span className="text-slate-600 font-normal">Pending</span>}
                    </p>
                  </div>
                  <div className="p-2.5 rounded bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Char Accuracy</span>
                    <p className="font-bold text-emerald-400 mt-0.5 font-mono">
                      {model.char_accuracy !== null && model.char_accuracy !== undefined ? `${model.char_accuracy.toFixed(1)}%` : <span className="text-slate-600 font-normal">Pending</span>}
                    </p>
                  </div>
                  <div className="p-2.5 rounded bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Test WER</span>
                    <p className="font-bold text-amber-400 mt-0.5 font-mono">
                      {model.wer !== null && model.wer !== undefined ? `${(model.wer * 100).toFixed(1)}%` : <span className="text-slate-600 font-normal">Pending</span>}
                    </p>
                  </div>
                  <div className="p-2.5 rounded bg-slate-900 border border-slate-800">
                    <span className="text-[10px] text-slate-500 block">Latency</span>
                    <p className="font-bold text-indigo-400 mt-0.5 font-mono">
                      {model.inference_latency_ms !== null && model.inference_latency_ms !== undefined ? `${model.inference_latency_ms} ms` : <span className="text-slate-600 font-normal">Pending</span>}
                    </p>
                  </div>
                </div>

                {/* Training Config & Spec Details */}
                <div className="p-3 rounded-lg bg-slate-950 border border-slate-850 space-y-1.5 text-[11px] text-slate-400">
                  <div className="flex justify-between">
                    <span>Model Size:</span>
                    <span className="text-slate-200 font-mono">{model.model_size_mb ? `${model.model_size_mb} MB` : 'N/A'}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Parameter Count:</span>
                    <span className="text-slate-200 font-mono">
                      {model.param_count ? `${(model.param_count / 1e6).toFixed(1)}M params` : 'N/A'}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>Hardware:</span>
                    <span className="text-slate-200 font-mono">{model.hardware_used}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Dataset:</span>
                    <span className="text-slate-200 font-mono">{model.dataset_version}</span>
                  </div>
                </div>

                <div className="p-2.5 rounded bg-slate-900/60 border border-slate-800 text-[11px] text-slate-400 leading-relaxed">
                  {model.compatibility_note}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
