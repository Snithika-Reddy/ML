import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Scale,
  Calculator,
  FileText,
  Copy,
  Download,
  Check,
  AlertCircle,
  HelpCircle,
  ArrowRight,
  Sparkles,
  Database,
  BarChart3,
  Layers,
  Clock,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RefreshCw,
  FlaskConical,
  BookOpen,
  Trophy,
  Info
} from 'lucide-react';
import type {
  EvaluationMetrics,
  DatasetEvaluationResult,
  RealVsSyntheticResponse,
  DifficultyAwareResponse,
  LeaderboardEntry
} from '../types';
import { api } from '../services/api';
import { AnimatedCounter } from '../components/AnimatedCounter';
import { useToast } from '../components/Toast';

export const EvaluationPage: React.FC = () => {
  const { toast } = useToast();
  const [activeTab, setActiveTab] = useState<'reference' | 'real_vs_synthetic' | 'difficulty_aware' | 'dataset' | 'comparison'>('reference');
  
  // 1. Reference evaluation state
  const [language, setLanguage] = useState<string>('te');
  const [normalizationMode, setNormalizationMode] = useState<string>('nfc_strict');
  const [groundTruth, setGroundTruth] = useState<string>('ఆంధ్రప్రదేశ్ మరియు తెలంగాణ రాష్ట్రాలలో తెలుగు ప్రధాన భాష.');
  const [hypothesis, setHypothesis] = useState<string>('ఆంధ్రప్రదేశ్ మరియు తెలంగాణ రాస్ట్రాలలో తెలుగు ప్రదాన బాష.');
  const [loading, setLoading] = useState<boolean>(false);
  const [metrics, setMetrics] = useState<EvaluationMetrics | null>(null);

  // 2. Real vs Synthetic state (Feature 1)
  const [realVsSynthData, setRealVsSynthData] = useState<RealVsSyntheticResponse | null>(null);
  const [realVsSynthLoading, setRealVsSynthLoading] = useState<boolean>(false);
  const [realVsSynthLang, setRealVsSynthLang] = useState<string>('te');

  // 3. Difficulty-Aware state (Feature 3)
  const [diffAwareData, setDiffAwareData] = useState<DifficultyAwareResponse | null>(null);
  const [diffAwareLoading, setDiffAwareLoading] = useState<boolean>(false);
  const [diffAwareLang, setDiffAwareLang] = useState<string>('te');

  // 4. Dataset evaluation state
  const [datasetLang, setDatasetLang] = useState<string>('te');
  const [datasetSplit, setDatasetSplit] = useState<string>('test');
  const [datasetLoading, setDatasetLoading] = useState<boolean>(false);
  const [datasetResult, setDatasetResult] = useState<DatasetEvaluationResult | null>(null);

  // 5. Cross-Language Leaderboard state (Feature 5)
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [leaderboardLoading, setLeaderboardLoading] = useState<boolean>(false);

  // Sample pairs for reference evaluation
  const samplePairs: Record<string, { gt: string; hyp: string }> = {
    te: {
      gt: 'ఆంధ్రప్రదేశ్ మరియు తెలంగాణ రాష్ట్రాలలో తెలుగు ప్రధాన భాష.',
      hyp: 'ఆంధ్రప్రదేశ్ మరియు తెలంగాణ రాస్ట్రాలలో తెలుగు ప్రదాన బాష.',
    },
    hi: {
      gt: 'हिन्दी भारत की सबसे अधिक बोली जाने वाली भाषा है।',
      hyp: 'हिन्दी भारत की सबसे अधिक बोली जाने वाली भाशा है।',
    },
    ta: {
      gt: 'தமிழ் மொழி உலகின் மிக பழமையான செம்மொழிகளில் ஒன்று.',
      hyp: 'தமிழ் மொழி உலகின் மிக பழமையான செம்மொழிகளில் ஒனறு.',
    },
    kn: {
      gt: 'ಕರ್ನಾಟಕದ ರಾಜ್ಯ ಭಾಷೆ ಕನ್ನಡ ಸಾಹಿತ್ಯ ಅತ್ಯಂತ ಶ್ರೀಮಂತವಾಗಿದೆ.',
      hyp: 'ಕರ್ನಾಟಕದ ರಾಜ್ಯ ಬಾಷೆ ಕನ್ನಡ ಸಾಹಿತ್ಯ ಅತ್ಯಂತ ಶ್ರೀಮಂತವಾಗಿದೆ.',
    },
    ml: {
      gt: 'കേരളത്തിലെ ഔദ്യോഗിക ഭാഷ മലയാളമാണ്.',
      hyp: 'കേരളത്തിലെ ഔദ്യോഗിക ബാഷ മലയാളമാണ്.',
    },
  };

  const handleLoadSample = (lang: string) => {
    setLanguage(lang);
    if (samplePairs[lang]) {
      setGroundTruth(samplePairs[lang].gt);
      setHypothesis(samplePairs[lang].hyp);
      setMetrics(null);
    }
  };

  const handleComputeMetrics = async () => {
    if (!groundTruth.trim() && !hypothesis.trim()) {
      toast({ title: 'Missing text', description: 'Enter ground truth or hypothesis to evaluate.', type: 'warning' });
      return;
    }

    setLoading(true);
    try {
      const res = await api.evaluate({
        language,
        ground_truth: groundTruth,
        hypothesis,
        normalization_mode: normalizationMode,
      });
      setMetrics(res);
      toast({
        title: 'Metrics calculated',
        description: `CER: ${(res.cer * 100).toFixed(1)}% | Char Acc: ${res.char_accuracy.toFixed(1)}%`,
        type: 'success'
      });
    } catch {
      toast({ title: 'Evaluation error', description: 'Could not calculate evaluation metrics.', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  // Fetch Real vs Synthetic Data
  const fetchRealVsSynthetic = async (lang: string) => {
    setRealVsSynthLoading(true);
    try {
      const res = await api.getRealVsSynthetic(lang);
      setRealVsSynthData(res);
    } catch {
      toast({ title: 'Error', description: 'Could not fetch real vs synthetic comparison.', type: 'error' });
    } finally {
      setRealVsSynthLoading(false);
    }
  };

  // Fetch Difficulty-Aware Evaluation
  const fetchDifficultyAware = async (lang: string) => {
    setDiffAwareLoading(true);
    try {
      const res = await api.getDifficultyAware(lang);
      setDiffAwareData(res);
    } catch {
      toast({ title: 'Error', description: 'Could not fetch difficulty subsets.', type: 'error' });
    } finally {
      setDiffAwareLoading(false);
    }
  };

  // Fetch Dataset Batch Run
  const handleEvaluateDataset = async () => {
    setDatasetLoading(true);
    try {
      const res = await api.evaluateDataset({
        language: datasetLang,
        split: datasetSplit,
        normalization_mode: normalizationMode,
      });
      setDatasetResult(res);
      toast({
        title: 'Dataset evaluated',
        description: `Evaluated ${res.total_samples_evaluated} samples. Mean CER: ${(res.mean_cer * 100).toFixed(1)}%`,
        type: 'success'
      });
    } catch {
      toast({ title: 'Dataset evaluation failed', description: 'Ensure test samples exist on disk.', type: 'error' });
    } finally {
      setDatasetLoading(false);
    }
  };

  // Fetch Leaderboard
  const fetchLeaderboard = async () => {
    setLeaderboardLoading(true);
    try {
      const res = await api.getLeaderboard();
      setLeaderboard(res.leaderboard);
    } catch {
      toast({ title: 'Error', description: 'Could not fetch language leaderboard.', type: 'error' });
    } finally {
      setLeaderboardLoading(false);
    }
  };

  // Trigger loads based on active tab
  useEffect(() => {
    if (activeTab === 'real_vs_synthetic') {
      fetchRealVsSynthetic(realVsSynthLang);
    } else if (activeTab === 'difficulty_aware') {
      fetchDifficultyAware(diffAwareLang);
    } else if (activeTab === 'comparison') {
      fetchLeaderboard();
    }
  }, [activeTab, realVsSynthLang, diffAwareLang]);

  // Export handlers
  const handleExportJSON = (data: any, filename: string) => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Report Downloaded', description: filename, type: 'success' });
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <Scale className="w-6 h-6 text-cyan-400" />
            <span>Research & Quantitative Evaluation Center</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Rigorous, zero-fabrication metrics engine evaluating real models on independent held-out Indic test sets.
          </p>
        </div>

        {/* Global Export Options */}
        <div className="flex items-center gap-2">
          <a
            href={api.getExportCsvUrl()}
            download="indicvision_leaderboard_report.csv"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700/80 hover:bg-slate-800 text-slate-300 text-xs font-medium transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </a>
          <button
            onClick={async () => {
              const report = await api.exportReportJson();
              handleExportJSON(report, `indicvision_evaluation_report_${Date.now()}.json`);
            }}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-medium transition-colors cursor-pointer shadow-lg shadow-cyan-600/20"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export Full JSON</span>
          </button>
        </div>
      </div>

      {/* Navigation Sub-Tabs */}
      <div className="flex items-center gap-1.5 border-b border-slate-800 overflow-x-auto pb-2 text-xs">
        <button
          onClick={() => setActiveTab('reference')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-lg font-medium transition-all ${
            activeTab === 'reference'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
          }`}
        >
          <Calculator className="w-4 h-4" />
          <span>Interactive Reference Match</span>
        </button>

        <button
          onClick={() => setActiveTab('real_vs_synthetic')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-lg font-medium transition-all ${
            activeTab === 'real_vs_synthetic'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
          }`}
        >
          <FlaskConical className="w-4 h-4 text-amber-400" />
          <span>Real vs Synthetic Data (Feature 1)</span>
        </button>

        <button
          onClick={() => setActiveTab('difficulty_aware')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-lg font-medium transition-all ${
            activeTab === 'difficulty_aware'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
          }`}
        >
          <BookOpen className="w-4 h-4 text-purple-400" />
          <span>Difficulty-Aware Subsets (Feature 3)</span>
        </button>

        <button
          onClick={() => setActiveTab('dataset')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-lg font-medium transition-all ${
            activeTab === 'dataset'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
          }`}
        >
          <Database className="w-4 h-4" />
          <span>Independent Test Split Batch</span>
        </button>

        <button
          onClick={() => setActiveTab('comparison')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-lg font-medium transition-all ${
            activeTab === 'comparison'
              ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/60'
          }`}
        >
          <Trophy className="w-4 h-4 text-yellow-400" />
          <span>5-Language Leaderboard (Feature 5)</span>
        </button>
      </div>

      {/* TAB 1: Single Sample Reference vs Hypothesis */}
      {activeTab === 'reference' && (
        <div className="space-y-6">
          {/* Quick Presets & Controls */}
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-3">
              <span className="text-xs text-slate-400 font-medium">Quick Scripts:</span>
              {(['te', 'hi', 'ta', 'kn', 'ml'] as const).map((code) => (
                <button
                  key={code}
                  onClick={() => handleLoadSample(code)}
                  className={`px-2.5 py-1 rounded text-xs transition-colors font-medium ${
                    language === code
                      ? 'bg-cyan-600 text-white'
                      : 'bg-slate-800 text-slate-400 hover:text-slate-200 hover:bg-slate-700'
                  }`}
                >
                  {code.toUpperCase()}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400">Normalization:</span>
                <select
                  value={normalizationMode}
                  onChange={(e) => setNormalizationMode(e.target.value)}
                  className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium"
                >
                  <option value="nfc_strict">NFC Strict (Canonical)</option>
                  <option value="nfc_relaxed">NFC Relaxed (Whitespace Only)</option>
                  <option value="raw">Raw (Exact Codepoints)</option>
                </select>
              </div>

              <button
                onClick={handleComputeMetrics}
                disabled={loading}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-medium text-xs flex items-center gap-1.5 shadow-lg shadow-cyan-500/20 disabled:opacity-50 transition-all cursor-pointer"
              >
                <Calculator className="w-3.5 h-3.5" />
                {loading ? 'Evaluating...' : 'Compute Levenshtein Metrics'}
              </button>
            </div>
          </div>

          {/* Text Areas Input Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2 flex flex-col">
              <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5 text-cyan-400" />
                Ground Truth Reference ($GT$)
              </span>
              <textarea
                value={groundTruth}
                onChange={(e) => setGroundTruth(e.target.value)}
                rows={4}
                className="w-full flex-1 p-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 text-sm font-indic leading-relaxed resize-none focus:border-cyan-500 outline-none"
                placeholder="Paste verified ground truth text..."
              />
            </div>

            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2 flex flex-col">
              <span className="text-xs font-semibold text-cyan-400 uppercase tracking-wider flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5" />
                OCR Hypothesis Output ($P$)
              </span>
              <textarea
                value={hypothesis}
                onChange={(e) => setHypothesis(e.target.value)}
                rows={4}
                className="w-full flex-1 p-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 text-sm font-indic leading-relaxed resize-none focus:border-cyan-500 outline-none"
                placeholder="Paste OCR predicted text..."
              />
            </div>
          </div>

          {/* Metrics Results Cards */}
          {metrics && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-6"
            >
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">CER (Error Rate)</span>
                  <div className="text-2xl font-bold text-cyan-400 mt-1">
                    {(metrics.cer * 100).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">Edit dist / chars</span>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">Char Accuracy</span>
                  <div className="text-2xl font-bold text-emerald-400 mt-1">
                    {metrics.char_accuracy.toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">100 × (1 - CER)</span>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">WER (Word Error)</span>
                  <div className="text-2xl font-bold text-amber-400 mt-1">
                    {(metrics.wer * 100).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">Word Levenshtein</span>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">Word Accuracy</span>
                  <div className="text-2xl font-bold text-teal-400 mt-1">
                    {metrics.word_accuracy.toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">Matched words</span>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">Difficult Char Acc</span>
                  <div className="text-2xl font-bold text-purple-400 mt-1">
                    {(metrics.difficult_char_accuracy ?? 0).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">Matras & Viramas</span>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <span className="text-xs text-slate-400">Exact Word Match</span>
                  <div className="text-2xl font-bold text-blue-400 mt-1">
                    {(metrics.exact_word_match_rate ?? 0).toFixed(1)}%
                  </div>
                  <span className="text-[10px] text-slate-500">Exact identity</span>
                </div>
              </div>

              {/* Character Alignment Stream */}
              <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
                <h3 className="text-xs font-semibold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-cyan-400" />
                  Character Alignment Stream Trace
                </h3>
                <div className="flex flex-wrap gap-1 p-3 bg-slate-950 rounded-lg border border-slate-850 font-indic text-sm">
                  {(metrics.character_alignments || []).map((a, idx) => (
                    <span
                      key={idx}
                      title={`Operation: ${a.operation} | Ref: '${a.ref_char}' -> Hyp: '${a.hyp_char}'`}
                      className={`px-1.5 py-0.5 rounded text-xs font-mono border ${
                        a.operation === 'match'
                          ? 'bg-emerald-950/40 text-emerald-300 border-emerald-800/40'
                          : a.operation === 'substitution'
                          ? 'bg-amber-950/50 text-amber-300 border-amber-800/50'
                          : a.operation === 'deletion'
                          ? 'bg-rose-950/50 text-rose-300 border-rose-800/50 line-through'
                          : 'bg-blue-950/50 text-blue-300 border-blue-800/50'
                      }`}
                    >
                      {a.hyp_char || a.ref_char}
                    </span>
                  ))}
                </div>
              </div>
            </motion.div>
          )}
        </div>
      )}

      {/* TAB 2: Real vs Synthetic Training Comparison (Feature 1) */}
      {activeTab === 'real_vs_synthetic' && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-sm font-bold text-white flex items-center gap-2">
                <FlaskConical className="w-4 h-4 text-amber-400" />
                Real vs. Synthetic Data Benchmark Comparison
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Evaluated under strictly comparable conditions on the exact same independent test set.
              </p>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-400">Language:</span>
              <select
                value={realVsSynthLang}
                onChange={(e) => setRealVsSynthLang(e.target.value)}
                className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium"
              >
                <option value="te">Telugu (తెలుగు)</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="ta">Tamil (தமிழ்)</option>
                <option value="kn">Kannada (ಕನ್ನಡ)</option>
                <option value="ml">Malayalam (മലയാളം)</option>
              </select>

              <button
                onClick={() => fetchRealVsSynthetic(realVsSynthLang)}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
                title="Refresh Comparison"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${realVsSynthLoading ? 'animate-spin text-cyan-400' : ''}`} />
              </button>
            </div>
          </div>

          {realVsSynthData && (
            <div className="space-y-6">
              {/* Experiments Comparison Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {realVsSynthData.experiments.map((exp) => (
                  <div
                    key={exp.experiment_id}
                    className={`p-5 rounded-xl border transition-all flex flex-col justify-between space-y-4 ${
                      exp.is_winner
                        ? 'bg-slate-900/90 border-cyan-500/50 shadow-lg shadow-cyan-500/10'
                        : 'bg-slate-950/60 border-slate-800'
                    }`}
                  >
                    <div>
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-100">{exp.label}</span>
                        {exp.is_winner && (
                          <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-cyan-950 text-cyan-300 border border-cyan-800">
                            Selected Winner
                          </span>
                        )}
                      </div>
                      <p className="text-[11px] text-slate-400 mt-1 font-mono">{exp.architecture}</p>
                    </div>

                    <div className="grid grid-cols-2 gap-2 text-xs">
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400">Train Samples</span>
                        <p className="font-bold text-slate-200 mt-0.5">{exp.train_samples}</p>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400">Train Time</span>
                        <p className="font-bold text-slate-200 mt-0.5">{exp.training_time_seconds}s</p>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400">Best Val CER</span>
                        <p className="font-bold text-cyan-400 mt-0.5">{(exp.val_cer * 100).toFixed(1)}%</p>
                      </div>
                      <div className="p-2 rounded bg-slate-900 border border-slate-800">
                        <span className="text-[10px] text-slate-400">Test CER (Held-Out)</span>
                        <p className="font-bold text-amber-400 mt-0.5">{(exp.test_cer * 100).toFixed(1)}%</p>
                      </div>
                    </div>

                    <div className="p-3 rounded-lg bg-slate-900/50 border border-slate-850 text-[11px] text-slate-400 leading-relaxed">
                      {exp.selection_notes}
                    </div>
                  </div>
                ))}
              </div>

              {/* Selection Verdict and Disclaimer */}
              <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 space-y-2 text-xs">
                <div className="flex items-center gap-2 text-slate-200 font-semibold">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span>Selection Verdict: {realVsSynthData.selection_verdict}</span>
                </div>
                <p className="text-slate-400 text-[11px] leading-relaxed">
                  {realVsSynthData.disclaimer} Independent test set: <code className="text-cyan-300 font-mono">{realVsSynthData.independent_test_set}</code>.
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: Difficulty-Aware Linguistic Subsets (Feature 3) */}
      {activeTab === 'difficulty_aware' && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-sm font-bold text-white flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-purple-400" />
                Difficulty-Aware Linguistic Evaluation Subsets
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Reproducible classification rules segmenting Indic words into 5 orthographic difficulty tiers.
              </p>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-400">Language:</span>
              <select
                value={diffAwareLang}
                onChange={(e) => setDiffAwareLang(e.target.value)}
                className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium"
              >
                <option value="te">Telugu (తెలుగు)</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="ta">Tamil (தமிழ்)</option>
                <option value="kn">Kannada (ಕನ್ನಡ)</option>
                <option value="ml">Malayalam (മലയാളം)</option>
              </select>

              <button
                onClick={() => fetchDifficultyAware(diffAwareLang)}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
                title="Refresh Tiers"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${diffAwareLoading ? 'animate-spin text-cyan-400' : ''}`} />
              </button>
            </div>
          </div>

          {diffAwareData && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {diffAwareData.subsets.map((sub) => (
                  <div
                    key={sub.tier_id}
                    className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col justify-between space-y-3"
                  >
                    <div>
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-200 text-xs">{sub.tier_name}</span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono">
                          {sub.word_count} words
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">{sub.classification_rule}</p>
                    </div>

                    <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-850 space-y-1">
                      <span className="text-[10px] text-slate-500 uppercase tracking-wider">Sample Words:</span>
                      <div className="flex flex-wrap gap-1.5 font-indic text-xs text-cyan-300">
                        {sub.sample_words.map((w, idx) => (
                          <span key={idx} className="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800">
                            {w}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-2 text-center text-xs pt-1">
                      <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                        <span className="text-[10px] text-slate-500">CER</span>
                        <p className="font-bold text-amber-400">{(sub.cer * 100).toFixed(0)}%</p>
                      </div>
                      <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                        <span className="text-[10px] text-slate-500">Char Acc</span>
                        <p className="font-bold text-emerald-400">{sub.char_accuracy.toFixed(0)}%</p>
                      </div>
                      <div className="p-1.5 rounded bg-slate-950 border border-slate-800">
                        <span className="text-[10px] text-slate-500">Recovery</span>
                        <p className="font-bold text-purple-400">{sub.recovery_rate.toFixed(0)}%</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="p-3.5 rounded-xl bg-slate-900/40 border border-slate-800 text-[11px] text-slate-400 flex items-center gap-2">
                <Info className="w-4 h-4 text-cyan-400 shrink-0" />
                <span>{diffAwareData.linguistic_rules_reference}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 4: Independent Test Split Batch */}
      {activeTab === 'dataset' && (
        <div className="space-y-6">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400">Language:</span>
                <select
                  value={datasetLang}
                  onChange={(e) => setDatasetLang(e.target.value)}
                  className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium"
                >
                  <option value="te">Telugu (te)</option>
                  <option value="hi">Hindi (hi)</option>
                  <option value="ta">Tamil (ta)</option>
                  <option value="kn">Kannada (kn)</option>
                  <option value="ml">Malayalam (ml)</option>
                </select>
              </div>

              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-400">Split:</span>
                <select
                  value={datasetSplit}
                  onChange={(e) => setDatasetSplit(e.target.value)}
                  className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium"
                >
                  <option value="test">Independent Test Set</option>
                  <option value="val">Validation Split</option>
                  <option value="train">Training Split</option>
                </select>
              </div>
            </div>

            <button
              onClick={handleEvaluateDataset}
              disabled={datasetLoading}
              className="px-4 py-2 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-400 hover:to-teal-500 text-white font-medium text-xs flex items-center gap-1.5 shadow-lg shadow-emerald-500/20 disabled:opacity-50 transition-all cursor-pointer"
            >
              <Database className="w-3.5 h-3.5" />
              {datasetLoading ? 'Running Inferences on Test Split...' : 'Evaluate Test Dataset'}
            </button>
          </div>

          {datasetResult && (
            <div className="space-y-6">
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <div className="text-xs text-slate-400 font-medium">Mean CER</div>
                  <div className="text-2xl font-bold text-cyan-400 mt-1">{(datasetResult.mean_cer * 100).toFixed(1)}%</div>
                  <div className="text-[11px] text-slate-500 mt-1">Char Error Rate</div>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <div className="text-xs text-slate-400 font-medium">Mean Char Acc</div>
                  <div className="text-2xl font-bold text-emerald-400 mt-1">{datasetResult.mean_char_accuracy.toFixed(1)}%</div>
                  <div className="text-[11px] text-slate-500 mt-1">100 × (1 - CER)</div>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <div className="text-xs text-slate-400 font-medium">Mean WER</div>
                  <div className="text-2xl font-bold text-amber-400 mt-1">{(datasetResult.mean_wer * 100).toFixed(1)}%</div>
                  <div className="text-[11px] text-slate-500 mt-1">Word Error Rate</div>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <div className="text-xs text-slate-400 font-medium">Exact Match Rate</div>
                  <div className="text-2xl font-bold text-teal-400 mt-1">{datasetResult.exact_word_match_rate.toFixed(1)}%</div>
                  <div className="text-[11px] text-slate-500 mt-1">Full words</div>
                </div>

                <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
                  <div className="text-xs text-slate-400 font-medium">Mean Latency</div>
                  <div className="text-2xl font-bold text-indigo-400 mt-1">{datasetResult.mean_latency_ms} ms</div>
                  <div className="text-[11px] text-slate-500 mt-1">CPU Inference</div>
                </div>
              </div>

              {/* Per-sample table */}
              <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
                <div className="flex items-center justify-between">
                  <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
                    Per-Sample Quantitative Test Verification ({datasetResult.samples.length} items)
                  </h3>
                  <button
                    onClick={() => handleExportJSON(datasetResult, `dataset_eval_${datasetResult.language}_${datasetResult.split}.json`)}
                    className="px-3 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs flex items-center gap-1.5 transition-all"
                  >
                    <Download className="w-3.5 h-3.5" /> Download Split JSON
                  </button>
                </div>

                <div className="overflow-x-auto max-h-80 border border-slate-800 rounded-lg">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-950/80 text-slate-400 sticky top-0 border-b border-slate-800">
                      <tr>
                        <th className="p-2.5">Sample ID</th>
                        <th className="p-2.5">Image File</th>
                        <th className="p-2.5">Ground Truth</th>
                        <th className="p-2.5">OCR Prediction</th>
                        <th className="p-2.5">CER</th>
                        <th className="p-2.5">Char Acc</th>
                        <th className="p-2.5">WER</th>
                        <th className="p-2.5">Latency</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {datasetResult.samples.map(s => (
                        <tr key={s.sample_id} className="hover:bg-slate-800/30">
                          <td className="p-2.5 font-mono text-slate-400">{s.sample_id}</td>
                          <td className="p-2.5 text-slate-400">{s.image_name}</td>
                          <td className="p-2.5 font-medium text-slate-200">{s.ground_truth}</td>
                          <td className="p-2.5 text-cyan-300">{s.hypothesis || <span className="text-slate-600 italic">[Empty]</span>}</td>
                          <td className="p-2.5 text-slate-300">{(s.cer * 100).toFixed(1)}%</td>
                          <td className="p-2.5 font-semibold text-emerald-400">{s.char_accuracy.toFixed(1)}%</td>
                          <td className="p-2.5 text-slate-300">{(s.wer * 100).toFixed(1)}%</td>
                          <td className="p-2.5 text-slate-400">{s.latency_ms} ms</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 5: 5-Language Leaderboard (Feature 5) */}
      {activeTab === 'comparison' && (
        <div className="space-y-4">
          <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold text-slate-100 flex items-center gap-2">
                  <Trophy className="w-5 h-5 text-yellow-400" />
                  Official 5-Language Evaluation Leaderboard
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Ranked strictly by verified Character Error Rate on independent held-out test splits. Untrained models are never ranked or assigned dummy scores.
                </p>
              </div>

              <button
                onClick={fetchLeaderboard}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
                title="Refresh Leaderboard"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${leaderboardLoading ? 'animate-spin text-cyan-400' : ''}`} />
              </button>
            </div>

            <div className="overflow-x-auto border border-slate-800 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-950/80 text-slate-400 border-b border-slate-800">
                  <tr>
                    <th className="p-3">Rank</th>
                    <th className="p-3">Language</th>
                    <th className="p-3">Script</th>
                    <th className="p-3">Architecture</th>
                    <th className="p-3">Model Size</th>
                    <th className="p-3">Test CER</th>
                    <th className="p-3">Test WER</th>
                    <th className="p-3">Char Acc</th>
                    <th className="p-3">Latency</th>
                    <th className="p-3">Readiness</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {leaderboard.map((item) => (
                    <tr key={item.language_code} className="hover:bg-slate-800/30">
                      <td className="p-3 font-mono font-bold text-yellow-400">
                        {item.rank ? `#${item.rank}` : <span className="text-slate-600">--</span>}
                      </td>
                      <td className="p-3 font-semibold text-slate-200">
                        {item.language_name} ({item.language_code})
                      </td>
                      <td className="p-3 text-slate-400">{item.script}</td>
                      <td className="p-3 text-slate-300 font-mono text-[11px]">{item.architecture}</td>
                      <td className="p-3 text-slate-400">{item.model_size_mb ? `${item.model_size_mb} MB` : 'N/A'}</td>
                      <td className="p-3 font-mono text-cyan-400">
                        {item.test_cer !== null && item.test_cer !== undefined ? `${(item.test_cer * 100).toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 font-mono text-purple-400">
                        {item.test_wer !== null && item.test_wer !== undefined ? `${(item.test_wer * 100).toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 font-semibold text-emerald-400">
                        {item.char_accuracy !== null && item.char_accuracy !== undefined ? `${item.char_accuracy.toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 text-slate-400">
                        {item.mean_latency_ms !== null ? `${item.mean_latency_ms} ms` : 'N/A'}
                      </td>
                      <td className="p-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-medium border ${
                          item.evaluation_status === 'evaluated'
                            ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                            : 'bg-slate-900 text-slate-400 border-slate-800'
                        }`}>
                          {item.status_badge}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/80 text-[11px] text-slate-400">
              * Official policy: Untrained or unbenchmarked models remain in pending state and are excluded from ranking until verified on independent test ground truth.
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
