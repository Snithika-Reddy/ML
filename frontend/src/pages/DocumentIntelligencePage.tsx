import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  FileSearch,
  ChevronLeft,
  ChevronRight,
  Search,
  Download,
  FileText,
  Upload,
  Layers,
  Copy,
  Check,
  Sparkles,
  AlertCircle,
  RefreshCw,
  FileCheck,
  Eye,
  Sliders,
  CheckCircle2,
  AlertTriangle
} from 'lucide-react';
import { useToast } from '../components/Toast';
import { api } from '../services/api';
import type { PDFOCRResponse, PageOCRResult } from '../types';

interface DocumentPageItem {
  pageNumber: number;
  title: string;
  text: string;
  regionsCount: number;
  confidence: number;
  keywords: string[];
  isScanned?: boolean;
  nativeText?: string;
  status: string;
  error?: string | null;
}

const DEFAULT_SAMPLE_PAGES: DocumentPageItem[] = [
  {
    pageNumber: 1,
    title: 'Cover & Executive Summary',
    text: 'భారతదేశ సాంకేతిక పరిజ్ఞాన నివేదిక 2026. కృత్రిమ మేధస్సు మరియు భారతీయ భాషల అభివృద్ధి. ఈ నివేదిక తెలుగు, హిందీ, తమిళ, కన్నడ మరియు మలయాళ భాషల కోసం ఆప్టికల్ క్యారెక్టర్ రికగ్నిషన్ వ్యవస్థల రూపకల్పనను వివరిస్తుంది.',
    regionsCount: 4,
    confidence: 0.94,
    keywords: ['సాంకేతిక', 'కృత్రిమ మేధస్సు', 'నివేదిక'],
    isScanned: true,
    nativeText: '',
    status: 'completed',
  },
  {
    pageNumber: 2,
    title: 'చట్టపరమైన సమాచారం & ప్రభుత్వ నిబంధనలు',
    text: 'ప్రభుత్వ సమాచార సాంకేతిక చట్టం మరియు డిజిటల్ డేటా పరిరక్షణ నిబంధనలు. అన్ని ప్రామాణిక పత్రాలు మరియు చారిత్రక గ్రంథాల సంరక్షణ కోసం యూనికోడ్ NFC ప్రమాణాలను తప్పనిసరిగా పాటించాలి.',
    regionsCount: 5,
    confidence: 0.92,
    keywords: ['ప్రభుత్వ', 'చట్టం', 'యూనికోడ్'],
    isScanned: false,
    nativeText: 'ప్రభుత్వ సమాచార సాంకేతిక చట్టం మరియు డిజిటల్ డేటా పరిరక్షణ నిబంధనలు.',
    status: 'completed',
  },
  {
    pageNumber: 3,
    title: 'విశ్వవిద్యాలయ పరిశోధన ఫలితాలు',
    text: 'విశ్వవిద్యాలయ పరిశోధన కేంద్రం విడుదల చేసిన వివరాలు. క్రన్న్ ఆర్కిటెక్చర్ మరియు అటెన్షన్ మెకానిజం ద్వారా అక్షర గుర్తింపు దోషాల రేటు గణనీయంగా తగ్గించబడింది. ప్రయోగశాల ఫలితాలు అత్యున్నత ఖచ్చితత్వాన్ని నమోదు చేశాయి.',
    regionsCount: 6,
    confidence: 0.95,
    keywords: ['విశ్వవిద్యాలయ', 'పరిశోధన', 'ఖచ్చితత్వం'],
    isScanned: true,
    nativeText: '',
    status: 'completed',
  },
];

export const DocumentIntelligencePage: React.FC = () => {
  const { toast } = useToast();
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [copied, setCopied] = useState<boolean>(false);
  
  // File & API execution state
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [language, setLanguage] = useState<string>('auto');
  const [pipelineMode, setPipelineMode] = useState<string>('printed');
  const [loading, setLoading] = useState<boolean>(false);
  const [progress, setProgress] = useState<number>(0);
  const [pdfResult, setPdfResult] = useState<PDFOCRResponse | null>(null);
  const [pages, setPages] = useState<DocumentPageItem[]>(DEFAULT_SAMPLE_PAGES);
  const [viewMode, setViewMode] = useState<'recognized' | 'native'>('recognized');

  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const activePageData = pages.find((p) => p.pageNumber === currentPage) || pages[0];

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
        toast({ title: 'Invalid format', description: 'Please select a PDF document file.', type: 'error' });
        return;
      }
      setUploadedFile(file);
      toast({ title: 'PDF Ready', description: `Loaded ${file.name} (${(file.size / 1024).toFixed(1)} KB)`, type: 'info' });
    }
  };

  const handleAnalyzePDF = async () => {
    if (!uploadedFile) {
      toast({ title: 'No PDF selected', description: 'Please choose or drag a PDF document first.', type: 'warning' });
      return;
    }

    setLoading(true);
    setProgress(15);
    const progressTimer = setInterval(() => {
      setProgress((p) => (p < 88 ? p + 12 : p));
    }, 250);

    try {
      const fd = new FormData();
      fd.append('file', uploadedFile);
      fd.append('language', language);
      fd.append('pipeline_mode', pipelineMode);

      const res = await api.recognizePDF(fd);
      clearInterval(progressTimer);
      setProgress(100);
      setPdfResult(res);

      // Convert backend PageOCRResult list to DocumentPageItem
      const mappedPages: DocumentPageItem[] = res.pages.map((p) => {
        // Extract top unique words as keywords
        const words = p.full_text
          .split(/[\s,.\-—।]+/g)
          .filter((w) => w.length > 3)
          .slice(0, 5);
        const uniqueKws = Array.from(new Set(words));

        return {
          pageNumber: p.page_number,
          title: `Document Page ${p.page_number} (${p.is_scanned ? 'Scanned' : 'Native Text'})`,
          text: p.full_text || (p.status === 'failed' ? `[Page error: ${p.error || 'Failed to render page'}]` : '[No text detected on page]'),
          regionsCount: p.regions.length,
          confidence: p.average_confidence,
          keywords: uniqueKws.length > 0 ? uniqueKws : ['పుట', 'సమాచారం'],
          isScanned: p.is_scanned,
          nativeText: p.native_text || '',
          status: p.status || 'completed',
          error: p.error,
        };
      });

      setPages(mappedPages);
      setCurrentPage(1);

      toast({
        title: 'PDF Analysis Complete',
        description: `Successfully processed ${res.total_pages} page(s) in ${Math.round(res.total_execution_ms)}ms`,
        type: 'success',
      });
    } catch (err: any) {
      clearInterval(progressTimer);
      const detail = err.response?.data?.detail || 'Failed to process PDF document with backend engine.';
      toast({ title: 'Processing error', description: detail, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  // Search across all pages
  const searchMatches = searchQuery.trim()
    ? pages.flatMap((p) => {
        const query = searchQuery.toLowerCase();
        const textLower = p.text.toLowerCase();
        if (textLower.includes(query)) {
          return [{ pageNumber: p.pageNumber, pageTitle: p.title, snippet: p.text }];
        }
        return [];
      })
    : [];

  const handleCopyPage = () => {
    const textToCopy = viewMode === 'native' && activePageData.nativeText ? activePageData.nativeText : activePageData.text;
    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    toast({ title: 'Copied page text to clipboard', type: 'success' });
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExportFullDoc = (format: 'txt' | 'json') => {
    let content = '';
    const docName = uploadedFile ? uploadedFile.name.replace(/\.pdf$/i, '') : 'document_intelligence';
    const filename = `${docName}_export.${format}`;

    if (format === 'txt') {
      content = pages
        .map((p) => `--- PAGE ${p.pageNumber}: ${p.title} ---\n${p.text}\n`)
        .join('\n');
    } else {
      content = JSON.stringify(
        {
          document: uploadedFile?.name || 'sample_multipage.pdf',
          total_pages: pages.length,
          average_confidence: pdfResult ? pdfResult.average_confidence : 0.94,
          pages: pages,
        },
        null,
        2
      );
    }

    const blob = new Blob([content], { type: format === 'json' ? 'application/json' : 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Document exported', description: `Saved ${filename}`, type: 'success' });
  };

  // Highlight search text inside paragraph
  const renderHighlightedText = (text: string, query: string) => {
    if (!query.trim()) return text;
    const parts = text.split(new RegExp(`(${query})`, 'gi'));
    return parts.map((part, i) =>
      part.toLowerCase() === query.toLowerCase() ? (
        <mark key={i} className="bg-cyan-500/30 text-cyan-200 px-1 py-0.5 rounded font-semibold border border-cyan-500/50">
          {part}
        </mark>
      ) : (
        part
      )
    );
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
            <FileSearch className="w-6 h-6 text-cyan-400" />
            <span>Document Intelligence & PDF Engine</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Multi-page Indic PDF processing • Native text extraction & high-res raster OCR • Page isolation resilience
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => handleExportFullDoc('txt')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-cyan-400" />
            <span>Export Full (TXT)</span>
          </button>
          <button
            onClick={() => handleExportFullDoc('json')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 text-xs font-medium transition-colors cursor-pointer"
          >
            <FileText className="w-3.5 h-3.5 text-indigo-400" />
            <span>Structured JSON</span>
          </button>
        </div>
      </div>

      {/* PDF Upload & Analysis Controls Bar */}
      <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-sm space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-3">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,application/pdf"
              onChange={handleFileSelect}
              className="hidden"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              className="flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-750 text-slate-200 border border-slate-700 text-xs font-medium transition-colors cursor-pointer"
            >
              <Upload className="w-3.5 h-3.5 text-cyan-400" />
              <span>{uploadedFile ? uploadedFile.name : 'Select PDF Document'}</span>
            </button>

            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 text-xs font-medium focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="auto">Auto-detect Script</option>
              <option value="te">Telugu (తెలుగు)</option>
              <option value="hi">Hindi (हिन्दी)</option>
              <option value="ta">Tamil (தமிழ்)</option>
              <option value="kn">Kannada (ಕನ್ನಡ)</option>
              <option value="ml">Malayalam (മലയാളം)</option>
            </select>

            <select
              value={pipelineMode}
              onChange={(e) => setPipelineMode(e.target.value)}
              className="px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 text-xs font-medium focus:outline-none focus:border-cyan-500 cursor-pointer"
            >
              <option value="printed">Printed Documents</option>
              <option value="scanned">Scanned / Archival Docs</option>
              <option value="handwritten">Handwritten Notes (Experimental)</option>
            </select>
          </div>

          <button
            onClick={handleAnalyzePDF}
            disabled={loading || !uploadedFile}
            className="flex items-center gap-2 px-4 py-1.5 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-semibold shadow-lg shadow-cyan-600/20 transition-all disabled:opacity-50 cursor-pointer"
          >
            {loading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <FileCheck className="w-3.5 h-3.5" />}
            <span>{loading ? 'Processing Pages...' : 'Analyze PDF'}</span>
          </button>
        </div>

        {/* Handwriting disclaimer alert */}
        {pipelineMode === 'handwritten' && (
          <div className="text-[11px] text-amber-300 bg-amber-500/10 border border-amber-500/20 px-3 py-2 rounded-lg flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 text-amber-400" />
            <span>
              <strong>Handwriting Limitation:</strong> Indic handwriting recognition is experimental. The system executes bilateral denoising, but deep checkpoints are trained on printed Indic corpora.
            </span>
          </div>
        )}

        {/* Progress indicator */}
        {loading && (
          <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <motion.div
              className="bg-gradient-to-r from-cyan-500 to-blue-500 h-1.5"
              style={{ width: `${progress}%` }}
              transition={{ ease: 'easeOut', duration: 0.3 }}
            />
          </div>
        )}
      </div>

      {/* Main Grid: Document Viewer & Search Index */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Side: Page Navigation & Multi-page Viewer (8 cols) */}
        <div className="lg:col-span-8 space-y-4">
          {/* Top Page Toolbar */}
          <div className="p-3.5 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-sm flex items-center justify-between">
            <div className="flex items-center gap-2">
              <button
                disabled={currentPage <= 1}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 disabled:opacity-40 transition-colors cursor-pointer"
                aria-label="Previous page"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="text-xs font-mono text-slate-300">
                Page <span className="font-bold text-cyan-400">{currentPage}</span> of {pages.length}
              </span>
              <button
                disabled={currentPage >= pages.length}
                onClick={() => setCurrentPage((p) => Math.min(pages.length, p + 1))}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 disabled:opacity-40 transition-colors cursor-pointer"
                aria-label="Next page"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>

            <div className="flex items-center gap-2 sm:gap-4 text-xs text-slate-400">
              {activePageData.isScanned !== undefined && (
                <span className={`px-2 py-0.5 rounded text-[10px] font-mono border ${
                  activePageData.isScanned
                    ? 'bg-amber-500/10 text-amber-300 border-amber-500/30'
                    : 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
                }`}>
                  {activePageData.isScanned ? 'Raster/Scanned' : 'Native Text'}
                </span>
              )}

              {activePageData.nativeText && (
                <div className="flex items-center bg-slate-950 rounded-lg p-0.5 border border-slate-800">
                  <button
                    onClick={() => setViewMode('recognized')}
                    className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors ${
                      viewMode === 'recognized' ? 'bg-cyan-600 text-white' : 'text-slate-400 hover:text-white'
                    }`}
                  >
                    Visual OCR
                  </button>
                  <button
                    onClick={() => setViewMode('native')}
                    className={`px-2 py-0.5 rounded text-[10px] font-medium transition-colors ${
                      viewMode === 'native' ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
                    }`}
                  >
                    Native Text
                  </button>
                </div>
              )}

              <span className="hidden sm:inline">
                Confidence: <strong className="font-mono text-emerald-400 font-normal">{(activePageData.confidence * 100).toFixed(0)}%</strong>
              </span>

              <button
                onClick={handleCopyPage}
                className="flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-750 text-slate-300 transition-colors cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                <span>Copy</span>
              </button>
            </div>
          </div>

          {/* Document Content Paper Canvas */}
          <div className="p-6 sm:p-8 rounded-xl border border-slate-800 bg-slate-950 shadow-2xl space-y-4 min-h-[420px]">
            <div className="border-b border-slate-800 pb-3 flex items-center justify-between">
              <div>
                <span className="text-[10px] font-mono text-cyan-400 uppercase tracking-wider block">
                  Document Page {activePageData.pageNumber}
                </span>
                <h3 className="text-base font-bold text-white font-indic">{activePageData.title}</h3>
              </div>
              <div className="flex items-center gap-2">
                <span className={`text-xs px-2.5 py-0.5 rounded-full border ${
                  activePageData.status === 'completed'
                    ? 'bg-slate-900 border-slate-800 text-slate-400'
                    : 'bg-rose-950/60 border-rose-800 text-rose-300'
                }`}>
                  {activePageData.regionsCount} Text Blocks
                </span>
              </div>
            </div>

            {activePageData.error && (
              <div className="p-3 rounded-lg bg-rose-950/40 border border-rose-800 text-xs text-rose-300 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
                <span>Page Processing Error: {activePageData.error}. Other pages were preserved safely.</span>
              </div>
            )}

            <p className="text-base leading-relaxed text-slate-200 font-indic whitespace-pre-wrap">
              {renderHighlightedText(
                viewMode === 'native' && activePageData.nativeText ? activePageData.nativeText : activePageData.text,
                searchQuery
              )}
            </p>

            <div className="pt-4 border-t border-slate-900 flex flex-wrap gap-2 items-center">
              <span className="text-[11px] text-slate-500 font-medium">Keywords:</span>
              {activePageData.keywords.map((kw, i) => (
                <button
                  key={i}
                  onClick={() => setSearchQuery(kw)}
                  className="px-2 py-0.5 rounded-full bg-slate-900 hover:bg-slate-850 text-cyan-300 border border-slate-800 text-[10px] font-indic transition-colors cursor-pointer"
                >
                  #{kw}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Right Side: Global In-Document Search & Cross-References (4 cols) */}
        <div className="lg:col-span-4 space-y-4">
          <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-3">
            <h3 className="text-xs font-bold text-white flex items-center gap-2">
              <Search className="w-3.5 h-3.5 text-cyan-400" />
              <span>Full-Text Document Search</span>
            </h3>

            <div className="relative">
              <Search className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search across all pages (e.g., నివేదిక, చట్టం)..."
                className="w-full pl-9 pr-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-200 font-indic focus:outline-none focus:border-cyan-500"
              />
            </div>

            {searchQuery.trim() && (
              <div className="space-y-2 pt-2">
                <span className="text-[11px] text-slate-400 font-medium block">
                  Found {searchMatches.length} matching page(s):
                </span>

                {searchMatches.length === 0 ? (
                  <p className="text-xs text-slate-500 italic py-4 text-center">No match found.</p>
                ) : (
                  <div className="space-y-2 max-h-[260px] overflow-y-auto">
                    {searchMatches.map((m, idx) => (
                      <div
                        key={idx}
                        onClick={() => setCurrentPage(m.pageNumber)}
                        className={`p-2.5 rounded-lg border text-xs cursor-pointer transition-colors ${
                          currentPage === m.pageNumber
                            ? 'bg-cyan-950/60 border-cyan-500 text-cyan-200'
                            : 'bg-slate-950/80 border-slate-800 hover:bg-slate-850 text-slate-300'
                        }`}
                      >
                        <div className="flex justify-between items-center text-[10px] text-slate-400 mb-1">
                          <span className="font-semibold text-cyan-400">Page {m.pageNumber}</span>
                          <span className="truncate max-w-[120px]">{m.pageTitle}</span>
                        </div>
                        <p className="text-[11px] line-clamp-2 font-indic text-slate-300">
                          {renderHighlightedText(m.snippet, searchQuery)}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Quick Page Index List */}
          <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/50 backdrop-blur-sm space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-white block">Document Page Index:</span>
              <span className="text-[10px] font-mono text-slate-400">{pages.length} Pages Total</span>
            </div>
            <div className="space-y-1.5 max-h-[320px] overflow-y-auto">
              {pages.map((p) => (
                <button
                  key={p.pageNumber}
                  onClick={() => setCurrentPage(p.pageNumber)}
                  className={`w-full flex items-center justify-between p-2 rounded-lg text-xs font-indic transition-colors text-left cursor-pointer ${
                    currentPage === p.pageNumber
                      ? 'bg-slate-800 text-cyan-300 font-semibold border border-cyan-800/60'
                      : 'hover:bg-slate-850 text-slate-400'
                  }`}
                >
                  <div className="flex items-center gap-1.5 truncate">
                    <span className="text-[10px] font-mono text-slate-500">P{p.pageNumber}</span>
                    <span className="truncate">{p.title}</span>
                  </div>
                  <div className="flex items-center gap-1.5 ml-2">
                    {p.isScanned && (
                      <span className="text-[9px] px-1 py-0.2 rounded bg-amber-950 text-amber-400 border border-amber-800">
                        Scan
                      </span>
                    )}
                    <span className="text-[10px] font-mono text-slate-500">{(p.confidence * 100).toFixed(0)}%</span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
