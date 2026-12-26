import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Database,
  Layers,
  PieChart,
  AlertTriangle,
  FileCheck,
  Eye,
  RefreshCw,
  ExternalLink,
  Sparkles,
  ShieldCheck,
  FileSpreadsheet,
  Info,
  Search,
  Filter,
  BookOpen,
  CheckCircle2,
  XCircle,
  BarChart3,
  Hash
} from 'lucide-react';
import { api } from '../services/api';
import type { DatasetStats, DatasetManifestEntry, DatasetAnalyticsResponse } from '../types';
import { PlotlyChart } from '../components/PlotlyChart';
import { Skeleton } from '../components/Skeleton';
import { useToast } from '../components/Toast';

export const DatasetExplorerPage: React.FC = () => {
  const { toast } = useToast();
  const [analytics, setAnalytics] = useState<DatasetAnalyticsResponse | null>(null);
  const [datasets, setDatasets] = useState<Record<string, DatasetStats>>({});
  const [selectedLang, setSelectedLang] = useState<string>('te');
  const [samples, setSamples] = useState<DatasetManifestEntry[]>([]);
  const [activeTab, setActiveTab] = useState<'overview' | 'frequencies' | 'audit' | 'provenance' | 'samples'>('overview');
  const [charSearchQuery, setCharSearchQuery] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [loadingSamples, setLoadingSamples] = useState<boolean>(false);

  const fetchAllData = async () => {
    setLoading(true);
    try {
      const [analyticsRes, datasetsRes] = await Promise.all([
        api.getDatasetAnalytics(),
        api.getDatasets(),
      ]);
      setAnalytics(analyticsRes);
      setDatasets(datasetsRes.datasets || {});
    } catch (err) {
      console.error('Failed to load dataset analytics:', err);
      toast({ title: 'Error loading dataset analytics', description: 'Could not fetch repository manifests.', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const fetchSamples = async (lang: string) => {
    setLoadingSamples(true);
    try {
      const res = await api.getDatasetSamples(lang, 25);
      setSamples(res.samples || []);
    } catch {
      setSamples([]);
    } finally {
      setLoadingSamples(false);
    }
  };

  useEffect(() => {
    fetchAllData();
  }, []);

  useEffect(() => {
    if (activeTab === 'samples') {
      fetchSamples(selectedLang);
    }
  }, [selectedLang, activeTab]);

  const activeDataset = datasets[selectedLang];

  // Language mapping helper
  const languageNames: Record<string, string> = {
    te: 'Telugu',
    hi: 'Hindi',
    ta: 'Tamil',
    kn: 'Kannada',
    ml: 'Malayalam',
  };

  // Aggregated metrics calculation
  const totalSamples = analytics
    ? Object.values(analytics.languages_summary).reduce((acc: number, curr: any) => acc + (curr.samples || 0), 0)
    : 0;

  const realSamplesCount = analytics?.real_vs_synthetic_counts?.real || 0;
  const syntheticSamplesCount = analytics?.real_vs_synthetic_counts?.synthetic || 0;
  const realPercent = totalSamples > 0 ? ((realSamplesCount / (realSamplesCount + syntheticSamplesCount)) * 100).toFixed(1) : '20.0';
  const synthPercent = totalSamples > 0 ? ((syntheticSamplesCount / (realSamplesCount + syntheticSamplesCount)) * 100).toFixed(1) : '80.0';

  // Character frequencies for selected language
  const rawFreqs = analytics?.character_frequencies?.[selectedLang] || {};
  const sortedChars = Object.entries(rawFreqs)
    .sort((a, b) => b[1] - a[1])
    .filter(([char]) => !charSearchQuery || char.includes(charSearchQuery) || char.charCodeAt(0).toString(16).includes(charSearchQuery.toLowerCase()));

  const topCharsForChart = sortedChars.slice(0, 15);

  return (
    <div className="space-y-6 pb-16">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <Database className="w-6 h-6 text-emerald-400" />
            <span>Dataset Analytics & Provenance Registry</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Ground-truth dataset manifests, split allocations, character frequencies, rare glyphs, and provenance
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={api.getExportDatasetCsvUrl(selectedLang)}
            download={`indicvision_${selectedLang}_dataset.csv`}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-950/40 hover:bg-emerald-900/60 text-emerald-300 border border-emerald-700/50 text-xs font-medium transition-colors cursor-pointer"
            title="Download verified dataset samples in CSV format"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />
            <span>Export Dataset CSV</span>
          </a>
          <a
            href={api.getExportJsonUrl()}
            download="indicvision_benchmark_report.json"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-cyan-400" />
            <span>Export JSON</span>
          </a>
          <button
            onClick={fetchAllData}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin text-emerald-400' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Top Metric KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Total Curated Samples</span>
            <Layers className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-white font-mono">
            {loading ? <Skeleton className="h-7 w-20" /> : totalSamples.toLocaleString()}
          </div>
          <span className="text-[11px] text-slate-500 block mt-0.5">Across 5 Indic scripts</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Split Composition</span>
            <PieChart className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="mt-2 text-lg font-bold text-cyan-300 font-mono">
            {loading ? <Skeleton className="h-7 w-24" /> : `${analytics?.global_split_counts?.train || 0} / ${analytics?.global_split_counts?.validation || 0} / ${analytics?.global_split_counts?.test || 0}`}
          </div>
          <span className="text-[11px] text-slate-500 block mt-0.5">80% Train • 10% Val • 10% Test</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Real vs Synthetic</span>
            <Database className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="mt-2 text-lg font-bold text-indigo-300 font-mono">
            {loading ? <Skeleton className="h-7 w-20" /> : `${realSamplesCount} (${realPercent}%) Real`}
          </div>
          <span className="text-[11px] text-slate-500 block mt-0.5">{syntheticSamplesCount} ({synthPercent}%) Synthetic</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm">
          <div className="flex items-center justify-between text-slate-400 text-xs">
            <span>Quality Audit</span>
            <ShieldCheck className="w-4 h-4 text-amber-400" />
          </div>
          <div className="mt-2 text-lg font-bold text-amber-300 font-mono">
            {loading ? <Skeleton className="h-7 w-16" /> : `${analytics?.invalid_samples?.length || 0} Filtered`}
          </div>
          <span className="text-[11px] text-slate-500 block mt-0.5">Zero corrupt / NaN samples</span>
        </div>
      </div>

      {/* Navigation Sub-Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-2 overflow-x-auto text-xs">
        <button
          onClick={() => setActiveTab('overview')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-medium transition-colors cursor-pointer ${
            activeTab === 'overview'
              ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 shadow-sm'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <PieChart className="w-4 h-4 text-emerald-400" />
          <span>Distributions & Splits</span>
        </button>

        <button
          onClick={() => setActiveTab('frequencies')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-medium transition-colors cursor-pointer ${
            activeTab === 'frequencies'
              ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 shadow-sm'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <BarChart3 className="w-4 h-4 text-cyan-400" />
          <span>Character Frequencies</span>
        </button>

        <button
          onClick={() => setActiveTab('audit')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-medium transition-colors cursor-pointer ${
            activeTab === 'audit'
              ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 shadow-sm'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <AlertTriangle className="w-4 h-4 text-amber-400" />
          <span>Rare Characters & Quality Audit</span>
        </button>

        <button
          onClick={() => setActiveTab('provenance')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-medium transition-colors cursor-pointer ${
            activeTab === 'provenance'
              ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 shadow-sm'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <BookOpen className="w-4 h-4 text-indigo-400" />
          <span>Provenance & Licenses</span>
        </button>

        <button
          onClick={() => setActiveTab('samples')}
          className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-medium transition-colors cursor-pointer ${
            activeTab === 'samples'
              ? 'bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 shadow-sm'
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900'
          }`}
        >
          <Eye className="w-4 h-4 text-violet-400" />
          <span>Ground Truth Samples</span>
        </button>
      </div>

      {/* Language Selector (visible on relevant tabs) */}
      {(activeTab === 'frequencies' || activeTab === 'audit' || activeTab === 'samples') && (
        <div className="flex items-center justify-between gap-4 p-3 rounded-xl bg-slate-900/60 border border-slate-800">
          <div className="flex items-center gap-2 overflow-x-auto text-xs">
            <span className="text-slate-400 text-xs font-semibold shrink-0">Filter Language:</span>
            {['te', 'hi', 'ta', 'kn', 'ml'].map((lang) => (
              <button
                key={lang}
                onClick={() => setSelectedLang(lang)}
                className={`px-3 py-1.5 rounded-lg font-medium transition-colors cursor-pointer ${
                  selectedLang === lang
                    ? 'bg-emerald-950/90 text-emerald-300 border border-emerald-700/80 shadow-sm'
                    : 'bg-slate-950 text-slate-400 hover:bg-slate-800 border border-slate-850'
                }`}
              >
                {languageNames[lang]} ({lang})
              </button>
            ))}
          </div>

          <span className="text-[11px] text-slate-400 hidden sm:inline font-mono">
            Active: <strong className="text-slate-200">{languageNames[selectedLang]}</strong> ({activeDataset?.script || 'Indic'} Script)
          </span>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 1: DISTRIBUTIONS & SPLITS (FEATURE 6 CORE) */}
      {/* ========================================================================= */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Samples Per Language */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <PieChart className="w-4 h-4 text-cyan-400" />
                  <span>Samples Per Language</span>
                </h3>
                <span className="text-[10px] text-slate-500 font-mono">5 Curated Scripts</span>
              </div>

              <PlotlyChart
                data={[
                  {
                    x: Object.keys(analytics?.languages_summary || {}).map((k) => languageNames[k] || k),
                    y: Object.values(analytics?.languages_summary || {}).map((v: any) => v.samples || 0),
                    type: 'bar',
                    marker: {
                      color: ['#06b6d4', '#6366f1', '#10b981', '#f59e0b', '#ec4899'],
                    },
                  },
                ]}
                layout={{
                  margin: { t: 10, r: 10, l: 30, b: 35 },
                  yaxis: { title: 'Samples', gridcolor: '#1e293b' },
                  xaxis: { gridcolor: '#1e293b' },
                }}
                style={{ width: '100%', height: '240px' }}
              />

              <div className="grid grid-cols-5 gap-2 text-center text-xs pt-2 border-t border-slate-800">
                {Object.entries(analytics?.languages_summary || {}).map(([code, meta]: [string, any]) => (
                  <div key={code} className="p-2 rounded bg-slate-950 border border-slate-850">
                    <span className="text-[10px] text-slate-400 block">{languageNames[code]}</span>
                    <span className="font-mono text-xs font-bold text-slate-200">{meta.samples}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Samples Per Task Distribution */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-400" />
                  <span>Samples Per Task & Modality</span>
                </h3>
                <span className="text-[10px] text-slate-500 font-mono">Modality Split</span>
              </div>

              <PlotlyChart
                data={[
                  {
                    labels: Object.keys(analytics?.tasks_distribution || {}).map((t) =>
                      t === 'printed_ocr' ? 'Printed Document OCR' : t === 'scene_text' ? 'Scene Text & Signboards' : 'Handwritten Forms'
                    ),
                    values: Object.values(analytics?.tasks_distribution || {}),
                    type: 'pie',
                    hole: 0.55,
                    marker: {
                      colors: ['#06b6d4', '#8b5cf6', '#f59e0b'],
                    },
                  },
                ]}
                layout={{
                  margin: { t: 10, r: 10, l: 10, b: 10 },
                  showlegend: true,
                  legend: { orientation: 'h', y: -0.1 },
                }}
                style={{ width: '100%', height: '240px' }}
              />

              <div className="p-3 rounded-lg bg-slate-950 border border-slate-850 text-xs text-slate-400 space-y-1">
                <p className="font-semibold text-slate-300">Modality Diversity Guarantee:</p>
                <p className="text-[11px] leading-relaxed">
                  Printed OCR covers book scans, government notices, and news articles. Scene text contains shop fronts, highway signboards, and low-contrast mobile snaps.
                </p>
              </div>
            </div>
          </div>

          {/* Splits Breakdown & Synthetic Balance */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-6 p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <h3 className="text-xs font-bold text-white flex items-center gap-2">
                <PieChart className="w-4 h-4 text-emerald-400" />
                <span>Dataset Split Allocation (Train / Validation / Test)</span>
              </h3>

              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-850 space-y-1">
                  <span className="text-xs text-slate-400 font-medium block">Train Split</span>
                  <span className="text-2xl font-bold text-emerald-400 font-mono">
                    {analytics?.global_split_counts?.train || 0}
                  </span>
                  <span className="text-[10px] text-slate-500 block">80.0% of total</span>
                </div>
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-850 space-y-1">
                  <span className="text-xs text-slate-400 font-medium block">Validation Split</span>
                  <span className="text-2xl font-bold text-cyan-400 font-mono">
                    {analytics?.global_split_counts?.validation || 0}
                  </span>
                  <span className="text-[10px] text-slate-500 block">10.0% of total</span>
                </div>
                <div className="p-4 rounded-xl bg-slate-950 border border-slate-850 space-y-1">
                  <span className="text-xs text-slate-400 font-medium block">Test Split</span>
                  <span className="text-2xl font-bold text-indigo-400 font-mono">
                    {analytics?.global_split_counts?.test || 0}
                  </span>
                  <span className="text-[10px] text-slate-500 block">10.0% of total</span>
                </div>
              </div>

              <p className="text-[11px] text-slate-400 leading-relaxed">
                Split partitioning enforces strict zero-leakage vocabulary separation. No evaluation sample words or images overlap with training subsets.
              </p>
            </div>

            <div className="lg:col-span-6 p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <h3 className="text-xs font-bold text-white flex items-center gap-2">
                <Database className="w-4 h-4 text-indigo-400" />
                <span>Real vs. Synthetic Sample Composition</span>
              </h3>

              <div className="space-y-3">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-semibold text-slate-300">Composition Bar:</span>
                  <span className="text-slate-400 font-mono">
                    {realSamplesCount} Real ({realPercent}%) • {syntheticSamplesCount} Synthetic ({synthPercent}%)
                  </span>
                </div>

                <div className="w-full bg-slate-800 rounded-full h-3 flex overflow-hidden">
                  <div
                    className="bg-emerald-500 h-3 transition-all duration-300"
                    style={{ width: `${realPercent}%` }}
                    title={`Real: ${realSamplesCount}`}
                  />
                  <div
                    className="bg-indigo-500 h-3 transition-all duration-300"
                    style={{ width: `${synthPercent}%` }}
                    title={`Synthetic: ${syntheticSamplesCount}`}
                  />
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs pt-1">
                  <div className="p-3 rounded-lg bg-emerald-950/20 border border-emerald-800/40 text-emerald-300">
                    <span className="font-semibold block">Real Samples ({realPercent}%)</span>
                    <span className="text-[11px] text-emerald-400/80 block mt-0.5">
                      Ground truth mobile photographs and scanned documents with genuine sensor noise, uneven lighting, and authentic paper texture.
                    </span>
                  </div>
                  <div className="p-3 rounded-lg bg-indigo-950/20 border border-indigo-800/40 text-indigo-300">
                    <span className="font-semibold block">Synthetic Samples ({synthPercent}%)</span>
                    <span className="text-[11px] text-indigo-400/80 block mt-0.5">
                      Algorithmic renders balancing rare conjunct aksharas, matras, and glyph sequences under varied font typographies.
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 2: CHARACTER FREQUENCIES (FEATURE 6) */}
      {/* ========================================================================= */}
      {activeTab === 'frequencies' && (
        <div className="space-y-6">
          <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
              <div>
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-cyan-400" />
                  <span>Top 15 Character Frequencies — {languageNames[selectedLang]}</span>
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Actual occurrences in the ground-truth text corpus
                </p>
              </div>

              <div className="relative w-full sm:w-64">
                <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
                <input
                  type="text"
                  placeholder="Filter by character or hex..."
                  value={charSearchQuery}
                  onChange={(e) => setCharSearchQuery(e.target.value)}
                  className="w-full pl-9 pr-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            {topCharsForChart.length > 0 && (
              <PlotlyChart
                data={[
                  {
                    x: topCharsForChart.map(([c]) => c),
                    y: topCharsForChart.map(([, count]) => count),
                    type: 'bar',
                    marker: {
                      color: '#06b6d4',
                    },
                  },
                ]}
                layout={{
                  margin: { t: 10, r: 10, l: 30, b: 35 },
                  yaxis: { title: 'Corpus Count', gridcolor: '#1e293b' },
                  xaxis: { gridcolor: '#1e293b', tickfont: { size: 14 } },
                }}
                style={{ width: '100%', height: '240px' }}
              />
            )}
          </div>

          {/* Full Frequency Table */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm overflow-hidden">
            <div className="p-4 border-b border-slate-800 flex items-center justify-between">
              <span className="text-xs font-bold text-white">
                All Observed Characters ({sortedChars.length} glyphs)
              </span>
              <span className="text-[11px] text-slate-500 font-mono">
                Language: {selectedLang}
              </span>
            </div>

            <div className="overflow-x-auto max-h-96">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-950/80 text-slate-400 border-b border-slate-800 font-medium sticky top-0">
                  <tr>
                    <th className="py-2.5 px-4">Glyph</th>
                    <th className="py-2.5 px-4">Unicode Code Point</th>
                    <th className="py-2.5 px-4">Character Type</th>
                    <th className="py-2.5 px-4">Corpus Count</th>
                    <th className="py-2.5 px-4">Distribution Bar</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-850">
                  {sortedChars.map(([char, count]) => {
                    const codePoint = `U+${char.charCodeAt(0).toString(16).toUpperCase().padStart(4, '0')}`;
                    const maxCount = sortedChars[0]?.[1] || 1;
                    const pct = Math.min(100, Math.round((count / maxCount) * 100));

                    return (
                      <tr key={codePoint + char} className="hover:bg-slate-800/40">
                        <td className="py-2.5 px-4 font-indic text-xl text-cyan-300 font-bold">{char}</td>
                        <td className="py-2.5 px-4 font-mono text-slate-400 text-[11px]">{codePoint}</td>
                        <td className="py-2.5 px-4 text-slate-300">
                          {char === '్' || char === '्' || char === '்' || char === '್' || char === '്' ? (
                            <span className="px-1.5 py-0.5 rounded bg-violet-950/80 text-violet-300 border border-violet-800/50 text-[10px]">
                              Virama / Halant
                            </span>
                          ) : (
                            <span className="px-1.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 text-[10px]">
                              Standard Akshara / Matra
                            </span>
                          )}
                        </td>
                        <td className="py-2.5 px-4 font-mono text-slate-200 font-semibold">{count}</td>
                        <td className="py-2.5 px-4 w-48">
                          <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                            <div className="bg-cyan-500 h-1.5" style={{ width: `${pct}%` }} />
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 3: RARE CHARACTERS & QUALITY AUDIT (FEATURE 6) */}
      {/* ========================================================================= */}
      {activeTab === 'audit' && (
        <div className="space-y-6">
          {/* Rare Characters Section */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm overflow-hidden">
            <div className="p-4 border-b border-slate-800 flex items-center justify-between">
              <div>
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-amber-400" />
                  <span>Rare Indic Characters & Archaic Glyphs ({languageNames[selectedLang]})</span>
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Long-tail characters with low corpus frequency requiring synthetic augmentation
                </p>
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-950/80 text-amber-400 border border-amber-800/60">
                Linguistic Tier: Difficult
              </span>
            </div>

            <div className="p-5">
              {(!analytics?.rare_characters?.[selectedLang] || analytics.rare_characters[selectedLang].length === 0) ? (
                <p className="text-xs text-slate-500 italic py-4 text-center">
                  No rare characters flagged for {languageNames[selectedLang]}.
                </p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                  {analytics.rare_characters[selectedLang].map((item, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-slate-950 border border-slate-850 flex items-center gap-3.5"
                    >
                      <div className="w-12 h-12 rounded-lg bg-amber-950/40 border border-amber-800/60 flex items-center justify-center font-indic text-2xl font-bold text-amber-300">
                        {item.char}
                      </div>
                      <div className="space-y-0.5">
                        <span className="font-mono text-xs font-bold text-slate-200">{item.code_point}</span>
                        <p className="text-[10px] text-amber-400/90">{item.category}</p>
                        <span className="text-[10px] text-slate-500 font-mono block">
                          Corpus count: {item.count}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Invalid Samples Quality Audit */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm overflow-hidden">
            <div className="p-4 border-b border-slate-800 flex items-center justify-between">
              <div>
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  <span>Quality Sanitization & Invalid Samples Audit</span>
                </h3>
                <p className="text-[11px] text-slate-400 mt-0.5">
                  Automated validation checks identifying corrupted images, empty labels, or invalid codepoints
                </p>
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-950/80 text-emerald-400 border border-emerald-800/60">
                Dataset Integrity Verified
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-950/80 text-slate-400 border-b border-slate-800 font-medium">
                  <tr>
                    <th className="py-2.5 px-4">Sample ID</th>
                    <th className="py-2.5 px-4">Language</th>
                    <th className="py-2.5 px-4">Detected Quality Issue</th>
                    <th className="py-2.5 px-4">Resolution / Action Taken</th>
                    <th className="py-2.5 px-4 text-right">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-850">
                  {(!analytics?.invalid_samples || analytics.invalid_samples.length === 0) ? (
                    <tr>
                      <td colSpan={5} className="py-6 text-center text-slate-500 italic">
                        All dataset samples passed strict integrity checks. Zero invalid samples detected.
                      </td>
                    </tr>
                  ) : (
                    analytics.invalid_samples.map((item, idx) => (
                      <tr key={idx} className="hover:bg-slate-800/40">
                        <td className="py-3 px-4 font-mono text-cyan-400 font-semibold">{item.sample_id}</td>
                        <td className="py-3 px-4 text-slate-300 font-semibold">{languageNames[item.language] || item.language}</td>
                        <td className="py-3 px-4 text-amber-300 flex items-center gap-1.5">
                          <AlertTriangle className="w-3.5 h-3.5 shrink-0 text-amber-400" />
                          <span>{item.issue}</span>
                        </td>
                        <td className="py-3 px-4 text-slate-400 font-mono text-[11px]">{item.action_taken}</td>
                        <td className="py-3 px-4 text-right">
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold bg-slate-900 text-slate-400 border border-slate-800">
                            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                            Quarantined
                          </span>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 4: DATASET PROVENANCE & LICENSES (FEATURE 6) */}
      {/* ========================================================================= */}
      {activeTab === 'provenance' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Provenance Sources */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <BookOpen className="w-4 h-4 text-cyan-400" />
                  <span>Dataset Provenance & Source Hierarchy</span>
                </h3>
                <span className="text-[10px] text-slate-500 font-mono">Academic Sources</span>
              </div>

              <div className="space-y-3">
                {analytics?.provenance_sources?.map((src, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-slate-950 border border-slate-850 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-200 text-xs">{src.source_name}</span>
                      <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-cyan-950/80 text-cyan-400 border border-cyan-800/60 font-mono">
                        {src.license}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed">{src.role}</p>
                    <div className="flex items-center gap-1.5 flex-wrap pt-1">
                      <span className="text-[10px] text-slate-500">Coverage:</span>
                      {src.languages.map((l) => (
                        <span key={l} className="px-1.5 py-0.2 rounded bg-slate-900 text-slate-300 border border-slate-800 text-[10px]">
                          {languageNames[l] || l}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* License Metadata & Open Source Terms */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h3 className="text-xs font-bold text-white flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  <span>License Metadata & Compliance</span>
                </h3>
                <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-950/80 text-emerald-400 border border-emerald-800/60">
                  Legally Usable
                </span>
              </div>

              <div className="space-y-3">
                {Object.entries(analytics?.license_metadata || {}).map(([key, val]) => (
                  <div key={key} className="p-3.5 rounded-xl bg-slate-950 border border-slate-850 space-y-1">
                    <span className="text-xs font-semibold text-slate-300 capitalize">{key.replace(/_/g, ' ')}:</span>
                    <p className="text-xs font-mono text-cyan-300">{val}</p>
                  </div>
                ))}

                <div className="p-3.5 rounded-lg bg-emerald-950/20 border border-emerald-800/40 text-xs text-emerald-300 leading-relaxed">
                  <p className="font-semibold text-emerald-200 mb-1">Ethical & Legal Compliance Notice</p>
                  IndicVision AI adheres strictly to the Open Data Commons and Creative Commons attribution frameworks. Synthetic text sets are rendered from public domain corpora (e.g. Wikisource, Oscar Indic) under permissive licenses.
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 5: GROUND TRUTH MANIFEST SAMPLES (EXISTING INSPECTOR PRESERVED) */}
      {/* ========================================================================= */}
      {activeTab === 'samples' && (
        <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold text-white flex items-center gap-2">
              <Eye className="w-4 h-4 text-cyan-400" />
              <span>Verified Ground Truth Manifest Samples ({languageNames[selectedLang]})</span>
            </h3>
            <span className="text-[11px] text-slate-500 font-mono">Showing {samples.length} records</span>
          </div>

          {loadingSamples ? (
            <div className="space-y-2">
              <Skeleton className="h-10 w-full" />
              <Skeleton className="h-10 w-full" />
            </div>
          ) : samples.length === 0 ? (
            <p className="text-xs text-slate-500 italic py-8 text-center">
              No sample records found for this language manifest.
            </p>
          ) : (
            <div className="divide-y divide-slate-850">
              {samples.map((s) => (
                <div key={s.sample_id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 font-mono text-[11px]">
                      <span className="font-semibold text-cyan-400">{s.sample_id}</span>
                      <span className="px-1.5 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800">
                        {s.category}
                      </span>
                    </div>
                    <p className="font-indic text-base text-slate-100 font-medium">{s.ground_truth_text}</p>
                  </div>
                  <div className="flex items-center gap-2 text-right">
                    <span className="text-[10px] text-slate-500 font-mono truncate max-w-xs">{s.image_file}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
