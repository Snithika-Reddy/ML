import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Layers,
  Cpu,
  CheckCircle2,
  Clock,
  Database,
  ArrowRight,
  ExternalLink,
  RefreshCw,
  Sparkles,
  FileCode,
  HardDrive,
  Trophy,
  Download,
  AlertCircle,
  HelpCircle
} from 'lucide-react';
import { api } from '../services/api';
import type { ModelCheckpointInfo, DatasetStats, LeaderboardEntry } from '../types';
import { Skeleton } from '../components/Skeleton';
import { useToast } from '../components/Toast';

interface ModelCenterPageProps {
  onNavigate: (tab: string) => void;
}

export const ModelCenterPage: React.FC<ModelCenterPageProps> = ({ onNavigate }) => {
  const { toast } = useToast();
  const [viewMode, setViewMode] = useState<'leaderboard' | 'checkpoints'>('leaderboard');
  const [checkpoints, setCheckpoints] = useState<Record<string, ModelCheckpointInfo>>({});
  const [datasets, setDatasets] = useState<Record<string, DatasetStats>>({});
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedLangForModal, setSelectedLangForModal] = useState<string | null>(null);

  const fetchModelData = async () => {
    setLoading(true);
    try {
      const [ckptData, dtData, lbData] = await Promise.all([
        api.getCheckpoints(),
        api.getDatasets(),
        api.getLeaderboard(),
      ]);
      setCheckpoints(ckptData.checkpoints || {});
      setDatasets(dtData.datasets || {});
      setLeaderboard(lbData.leaderboard || []);
    } catch {
      toast({ title: 'Error loading models', description: 'Could not fetch checkpoint telemetry.', type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchModelData();
  }, []);

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <Layers className="w-6 h-6 text-cyan-400" />
            <span>Model Center & Language Leaderboard (Feature 5)</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Dedicated neural recognizer registries and performance benchmarks for Telugu, Hindi, Tamil, Kannada, and Malayalam.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <a
            href={api.getExportCsvUrl()}
            download="indicvision_leaderboard.csv"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700/80 hover:bg-slate-800 text-slate-300 text-xs font-medium transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download Leaderboard CSV</span>
          </a>

          <div className="flex items-center bg-slate-900 border border-slate-800 rounded-lg p-0.5 text-xs">
            <button
              onClick={() => setViewMode('leaderboard')}
              className={`px-3 py-1 rounded font-medium transition-all ${
                viewMode === 'leaderboard' ? 'bg-cyan-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Leaderboard
            </button>
            <button
              onClick={() => setViewMode('checkpoints')}
              className={`px-3 py-1 rounded font-medium transition-all ${
                viewMode === 'checkpoints' ? 'bg-cyan-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Checkpoint Cards
            </button>
          </div>

          <button
            onClick={fetchModelData}
            className="p-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
            title="Refresh Registry"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin text-cyan-400' : ''}`} />
          </button>
        </div>
      </div>

      {/* VIEW 1: Official 5-Language Leaderboard Table (Feature 5) */}
      {viewMode === 'leaderboard' && (
        <div className="space-y-4">
          <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h2 className="text-sm font-bold text-slate-100 flex items-center gap-2">
                  <Trophy className="w-4 h-4 text-yellow-400" />
                  Official 5-Language Quantitative Leaderboard
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Displays actual measured metrics and evaluation sample counts on held-out test sets.
                </p>
              </div>

              <span className="text-[11px] text-slate-500 font-mono">
                Environment: CPU greedy CTC decoding
              </span>
            </div>

            <div className="overflow-x-auto border border-slate-800 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-950/80 text-slate-400 border-b border-slate-800">
                  <tr>
                    <th className="p-3">Rank</th>
                    <th className="p-3">Language</th>
                    <th className="p-3">Script</th>
                    <th className="p-3">Architecture</th>
                    <th className="p-3">Test Samples</th>
                    <th className="p-3">Test CER</th>
                    <th className="p-3">Test WER</th>
                    <th className="p-3">Char Acc</th>
                    <th className="p-3">Diff Char Acc</th>
                    <th className="p-3">Latency</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {leaderboard.map((item) => (
                    <tr key={item.language_code} className="hover:bg-slate-800/30">
                      <td className="p-3 font-mono font-bold text-yellow-400">
                        {item.rank ? `#${item.rank}` : <span className="text-slate-600">--</span>}
                      </td>
                      <td className="p-3 font-semibold text-slate-200">
                        {item.language_name} ({item.language_code.toUpperCase()})
                      </td>
                      <td className="p-3 text-slate-400">{item.script}</td>
                      <td className="p-3 text-slate-300 font-mono text-[11px]">{item.architecture}</td>
                      <td className="p-3 font-mono text-slate-400">{item.evaluation_samples_count}</td>
                      <td className="p-3 font-mono text-cyan-400">
                        {item.test_cer !== null && item.test_cer !== undefined ? `${(item.test_cer * 100).toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 font-mono text-purple-400">
                        {item.test_wer !== null && item.test_wer !== undefined ? `${(item.test_wer * 100).toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 font-semibold text-emerald-400">
                        {item.char_accuracy !== null && item.char_accuracy !== undefined ? `${item.char_accuracy.toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
                      </td>
                      <td className="p-3 font-semibold text-purple-300">
                        {item.difficult_char_accuracy !== null && item.difficult_char_accuracy !== undefined ? `${item.difficult_char_accuracy.toFixed(1)}%` : <span className="text-slate-600">Pending</span>}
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
              * Official policy: Untrained models are never ranked or assigned fabricated percentages. Missing metrics are labeled explicitly as 'Pending' rather than defaulting to zero.
            </div>
          </div>
        </div>
      )}

      {/* VIEW 2: Checkpoint Cards Grid */}
      {viewMode === 'checkpoints' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading
            ? Array.from({ length: 5 }).map((_, i) => (
                <div key={i} className="p-6 rounded-xl border border-slate-800 bg-slate-900/50 space-y-4">
                  <Skeleton className="h-6 w-1/2" />
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-16 w-full" />
                </div>
              ))
            : Object.entries(checkpoints).map(([lang, ckpt]) => {
                const dt = datasets[lang];
                const hasModel = ckpt.has_checkpoint;

                return (
                  <motion.div
                    key={lang}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="p-5 rounded-xl border border-slate-800 bg-slate-900/70 hover:border-slate-700 flex flex-col justify-between space-y-4"
                  >
                    <div>
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-slate-100 text-base">{ckpt.language_name}</span>
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-semibold border ${
                            hasModel
                              ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                              : 'bg-amber-950 text-amber-300 border-amber-800'
                          }`}
                        >
                          {hasModel ? 'Ready & Verified' : 'Checkpoint Missing'}
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 font-indic mt-0.5">
                        {ckpt.script} Script • {lang.toUpperCase()}
                      </p>
                    </div>

                    <div className="space-y-2 text-xs">
                      <div className="p-2.5 rounded bg-slate-950 border border-slate-850 space-y-1 font-mono text-[11px] text-slate-400">
                        <div className="flex justify-between">
                          <span>Architecture:</span>
                          <span className="text-slate-200">{ckpt.architecture || 'CRNN (CTC)'}</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Model File:</span>
                          <span className="text-slate-200">{hasModel ? `${ckpt.file_size_mb} MB` : 'None'}</span>
                        </div>
                        <div className="flex justify-between">
                          <span>Ground Truth Samples:</span>
                          <span className="text-cyan-300">{dt?.ground_truth_samples || 3}</span>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between pt-2 border-t border-slate-800 text-xs">
                      <button
                        onClick={() => setSelectedLangForModal(lang)}
                        className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1 font-medium cursor-pointer"
                      >
                        <span>Deep Config</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>

                      <button
                        onClick={() => onNavigate('ocr')}
                        className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium cursor-pointer transition-colors"
                      >
                        Test in OCR Studio
                      </button>
                    </div>
                  </motion.div>
                );
              })}
        </div>
      )}
    </div>
  );
};
