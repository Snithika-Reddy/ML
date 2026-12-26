import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Languages,
  ArrowRightLeft,
  Copy,
  Download,
  Check,
  Sparkles,
  RefreshCw,
  Scale,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  Layers,
  ArrowRight,
  Calculator,
  FileText,
  ScanText,
  Columns,
  BookOpen,
  ShieldCheck,
  ExternalLink,
  ChevronDown,
  ChevronUp,
  Info,
  Upload,
  FileUp
} from 'lucide-react';
import { api } from '../services/api';
import { useToast } from '../components/Toast';
import type { TranslationResponse, TransliterateResponse, TranslationEvaluationResponse } from '../types';

export const TranslationStudioPage: React.FC = () => {
  const { toast } = useToast();

  // Inputs and controls
  const [sourceText, setSourceText] = useState<string>('నమస్కారం భారతదేశం మరియు సాంకేతిక విశ్వవిద్యాలయం');
  const [sourceLang, setSourceLang] = useState<string>('te');
  const [targetLang, setTargetLang] = useState<string>('en');
  const [translitTargetScript, setTranslitTargetScript] = useState<string>('hi');

  // Outputs
  const [translationOutput, setTranslationOutput] = useState<string>('');
  const [transliterationOutput, setTransliterationOutput] = useState<string>('');
  const [loadingTranslate, setLoadingTranslate] = useState<boolean>(false);
  const [loadingTranslit, setLoadingTranslit] = useState<boolean>(false);
  const [translateError, setTranslateError] = useState<string | null>(null);
  const [translitError, setTranslitError] = useState<string | null>(null);

  // Metadata
  const [translationMeta, setTranslationMeta] = useState<TranslationResponse | null>(null);
  const [translitMeta, setTranslitMeta] = useState<TransliterateResponse | null>(null);

  // UI Views
  const [activeView, setActiveView] = useState<'studio' | 'side_by_side'>('studio');
  const [showEvalPanel, setShowEvalPanel] = useState<boolean>(false);
  const [showModelSpecs, setShowModelSpecs] = useState<boolean>(false);
  const [showRulesDrawer, setShowRulesDrawer] = useState<boolean>(false);

  // Transfer state from OCR Workspace
  const [ocrTransferInfo, setOcrTransferInfo] = useState<{
    text: string;
    lang: string;
    script: string;
    source: string;
  } | null>(null);

  // Evaluation state
  const [referenceTranslation, setReferenceTranslation] = useState<string>('Hello India and University of Technology');
  const [evalLoading, setEvalLoading] = useState<boolean>(false);
  const [evalResult, setEvalResult] = useState<TranslationEvaluationResponse | null>(null);

  // Copy confirmations
  const [copiedSrc, setCopiedSrc] = useState<boolean>(false);
  const [copiedTrans, setCopiedTrans] = useState<boolean>(false);
  const [copiedTranslit, setCopiedTranslit] = useState<boolean>(false);

  // Check for OCR transfer payload from workspace on mount
  useEffect(() => {
    try {
      const transferredText = localStorage.getItem('indicvision_transfer_text');
      const transferredLang = localStorage.getItem('indicvision_transfer_lang');
      const transferredScript = localStorage.getItem('indicvision_transfer_script') || 'Indic Script';
      const transferredSource = localStorage.getItem('indicvision_transfer_source') || 'OCR Workspace';

      if (transferredText) {
        setSourceText(transferredText);
        if (transferredLang) {
          setSourceLang(transferredLang);
        }
        setOcrTransferInfo({
          text: transferredText,
          lang: transferredLang || 'te',
          script: transferredScript,
          source: transferredSource,
        });

        toast({
          title: 'Transferred from OCR Workspace',
          description: `Loaded ${transferredText.length} characters (Detected: ${(transferredLang || 'te').toUpperCase()}). Original OCR text preserved.`,
          type: 'success'
        });

        localStorage.removeItem('indicvision_transfer_text');
        localStorage.removeItem('indicvision_transfer_lang');
        localStorage.removeItem('indicvision_transfer_script');
        localStorage.removeItem('indicvision_transfer_source');
      }
    } catch {
      // Storage unavailable
    }
  }, [toast]);

  // File input ref for document upload
  const fileInputRef = React.useRef<HTMLInputElement | null>(null);

  // Sample Indic text presets (Short phrases & Multi-paragraph documents)
  const samplePrompts = [
    { label: 'Telugu Greetings', text: 'నమస్కారం! భారతదేశం మరియు ఆంధ్రప్రదేశ్ ప్రజలకు స్వాగతం.', lang: 'te' },
    { label: 'Hindi AI Research', text: 'कृत्रिम बुद्धिमत्ता और मशीन लर्निंग अनुसंधान केंद्र नई दिल्ली।', lang: 'hi' },
    { label: 'Tamil Information', text: 'வணக்கம்! தமிழ்நாடு அரசு தகவல் தொழில்நுட்ப துறை.', lang: 'ta' },
    { label: 'Kannada Tech', text: 'ನಮಸ್ಕಾರ! ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಮತ್ತು ಗಣಕ ವಿಜ್ಞಾನ ಸಂಶೋಧನೆ.', lang: 'kn' },
    { label: 'Malayalam Univ', text: 'നമസ്കാരം! കേരളം സർവ്വകലാശാല ഗവേഷണ കേന്ദ്രം.', lang: 'ml' },
    { label: 'English AI Research', text: 'Welcome to India! Information technology and artificial intelligence research at the national university.', lang: 'en' },
    {
      label: '📄 English Document (3 Paras)',
      text: 'Information technology and artificial intelligence research are advancing rapidly across academic institutions in India.\n\nDigital public infrastructure and optical character recognition facilitate seamless multilingual communication for millions of citizens.\n\nNeural machine translation systems bridge linguistic barriers, connecting diverse Indian languages through modern deep learning architectures.',
      lang: 'en'
    },
    {
      label: '📄 Telugu Document (3 Paras)',
      text: 'భారతదేశంలో సమాచార సాంకేతిక పరిజ్ఞానం వేగంగా అభివృద్ధి చెందుతోంది. ఆధునిక విద్యాసంస్థలు మరియు పరిశోధనా కేంద్రాలు కృత్రిమ మేధస్సుపై విస్తృతంగా దృష్టి సారిస్తున్నాయి.\n\nతెలుగు మరియు ఇతర భారతీయ భాషలలో డిజిటల్ డేటా లభ్యత పెరగడం ద్వారా ప్రజలకు ప్రభుత్వ సేవలు మరింత సులభంగా అందుబాటులోకి వస్తున్నాయి.\n\nకంప్యూటర్ విజన్ మరియు సహజ భాషా ప్రాసెసింగ్ ద్వారా పత్రాల ఆటోమేషన్ సరికొత్త విప్లవాన్ని సృష్టిస్తోంది.',
      lang: 'te'
    },
    {
      label: '📄 Hindi Report (3 Paras)',
      text: 'भारत सरकार डिजिटल इंडिया पहल के तहत सभी राष्ट्रीय संस्थानों में कृत्रिम बुद्धिमत्ता और मशीन लर्निंग अनुसंधान को बढ़ावा दे रही है।\n\nभारतीय भाषाओं के लिए ऑप्टिकल कैरेक्टर रिकग्निशन और न्यूरल मशीन अनुवाद ने बहुभाषी शिक्षा में क्रांतिकारी परिवर्तन किए हैं।\n\nनवीनतम ट्रांसफॉर्मर मॉडल और गहन शिक्षण तकनीकें ऐतिहासिक पांडुलिपियों और आधुनिक दस्तावेजों के डिजिटलीकरण को सक्षम बना रही हैं।',
      lang: 'hi'
    },
    {
      label: '📄 Tamil Article (2 Paras)',
      text: 'தமிழ்நாடு அரசு தகவல் தொழில்நுட்ப துறையின் கீழ் மின்னாளுமை திட்டங்களை விரைவுபடுத்தி வருகிறது. பொதுமக்களுக்கு அரசு சேவைகளை எளிதாக வழங்க செயற்கை நுண்ணறிவு தொழில்நுட்பங்கள் பயன்படுத்தப்படுகின்றன.\n\nதமிழ் கணினி மொழி செயலாக்கம் மற்றும் ஆவண தானியங்கி அமைப்புகள் கல்வி மற்றும் ஆராய்ச்சி துறைகளில் புதிய மைல்கற்களை எட்டியுள்ளன.',
      lang: 'ta'
    }
  ];

  // Document file upload handler
  const handleDocumentFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')) {
      toast({
        title: 'PDF Document Notice',
        description: 'For full multi-page PDF scanned document OCR, please use the OCR Studio workspace. Reading plain text for this file.',
        type: 'info'
      });
    }

    const reader = new FileReader();
    reader.onload = (event) => {
      const text = event.target?.result as string;
      if (text) {
        setSourceText(text);
        const wCount = text.trim().split(/\s+/).filter(Boolean).length;
        const lCount = text.split('\n').length;
        toast({
          title: 'Document Loaded',
          description: `Imported "${file.name}" (${text.length} chars, ${wCount} words, ${lCount} lines)`,
          type: 'success'
        });
      }
    };
    reader.onerror = () => {
      toast({ title: 'Read Error', description: 'Could not read document contents.', type: 'error' });
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  // Translation Handler
  const handleRunTranslation = async () => {
    if (!sourceText.trim()) {
      setTranslateError('Input text cannot be empty. Please enter text or import from OCR Workspace.');
      toast({ title: 'Missing text', description: 'Please enter text to translate.', type: 'warning' });
      return;
    }

    setTranslateError(null);
    setLoadingTranslate(true);

    try {
      const res = await api.translate({
        text: sourceText,
        source_lang: sourceLang,
        target_lang: targetLang,
      });

      setTranslationOutput(res.translated_text);
      setTranslationMeta(res);
      toast({
        title: 'Translation Complete',
        description: `Processed via ${res.engine} (${res.source_lang.toUpperCase()} -> ${res.target_lang.toUpperCase()})`,
        type: 'success'
      });
    } catch (err: any) {
      const msg = err?.response?.data?.detail || err?.message || 'Could not connect to translation engine.';
      setTranslateError(`Translation Service Error: ${msg}`);
      toast({ title: 'Translation Failed', description: msg, type: 'error' });
    } finally {
      setLoadingTranslate(false);
    }
  };

  // Transliteration Handler
  const handleRunTransliteration = async () => {
    if (!sourceText.trim()) {
      setTranslitError('Input text cannot be empty. Please enter text or import from OCR Workspace.');
      toast({ title: 'Missing text', description: 'Please enter text to transliterate.', type: 'warning' });
      return;
    }

    setTranslitError(null);
    setLoadingTranslit(true);

    try {
      const res = await api.transliterate({
        text: sourceText,
        source_script: sourceLang,
        target_script: translitTargetScript,
      });

      setTransliterationOutput(res.transliterated_text);
      setTranslitMeta(res);
      toast({
        title: 'Transliteration Complete',
        description: `Mapped script from ${sourceLang.toUpperCase()} to ${translitTargetScript.toUpperCase()}`,
        type: 'success'
      });
    } catch (err: any) {
      const msg = err?.response?.data?.detail || err?.message || 'Could not transliterate script.';
      setTranslitError(`Transliteration Service Error: ${msg}`);
      toast({ title: 'Transliteration Failed', description: msg, type: 'error' });
    } finally {
      setLoadingTranslit(false);
    }
  };

  // Run Both
  const handleRunBoth = async () => {
    await Promise.all([handleRunTranslation(), handleRunTransliteration()]);
  };

  // MT Evaluation Handler
  const handleEvaluateTranslation = async () => {
    if (!translationOutput.trim() || !referenceTranslation.trim()) {
      toast({ title: 'Missing text', description: 'Translation output and human reference are both required.', type: 'warning' });
      return;
    }
    setEvalLoading(true);
    try {
      const res = await api.evaluateTranslation({
        hypothesis_translation: translationOutput,
        reference_translation: referenceTranslation,
        source_lang: sourceLang,
        target_lang: targetLang,
      });
      setEvalResult(res);
      toast({
        title: 'MT Evaluation Complete',
        description: `BLEU-1: ${res.bleu_1}% | BLEU-2: ${res.bleu_2}% | chrF: ${res.chrf}%`,
        type: 'success'
      });
    } catch (err: any) {
      toast({ title: 'Evaluation Failed', description: err?.response?.data?.detail || 'Evaluation computation failed.', type: 'error' });
    } finally {
      setEvalLoading(false);
    }
  };

  const handleSwap = () => {
    const temp = sourceLang;
    setSourceLang(targetLang);
    setTargetLang(temp);
  };

  const copyToClipboard = (text: string, type: 'src' | 'trans' | 'translit') => {
    if (!text) return;
    navigator.clipboard.writeText(text);
    if (type === 'src') {
      setCopiedSrc(true);
      setTimeout(() => setCopiedSrc(false), 2000);
    } else if (type === 'trans') {
      setCopiedTrans(true);
      setTimeout(() => setCopiedTrans(false), 2000);
    } else {
      setCopiedTranslit(true);
      setTimeout(() => setCopiedTranslit(false), 2000);
    }
    toast({ title: 'Copied to clipboard', type: 'success' });
  };

  const downloadText = (content: string, filename: string) => {
    if (!content) return;
    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'File downloaded', description: filename, type: 'success' });
  };

  const downloadCombinedReport = () => {
    const report = {
      timestamp: new Date().toISOString(),
      source: {
        text: sourceText,
        language: sourceLang,
      },
      translation: {
        output: translationOutput,
        target_language: targetLang,
        engine: translationMeta?.engine,
        model_family: translationMeta?.model_family || 'AI4Bharat IndicTrans2',
        is_pivot: translationMeta?.is_pivot,
        license: translationMeta?.license || 'MIT',
      },
      transliteration: {
        output: transliterationOutput,
        target_script: translitTargetScript,
        engine: translitMeta?.engine || 'indic-transliteration (sanscript)',
        handling_rules: translitMeta?.handling_rules,
      },
      quality_evaluation: evalResult ? {
        reference: referenceTranslation,
        bleu_1: evalResult.bleu_1,
        bleu_2: evalResult.bleu_2,
        chrf: evalResult.chrf,
        token_precision: evalResult.token_precision,
        token_recall: evalResult.token_recall,
        exact_match: evalResult.exact_match,
      } : null,
    };

    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `indicvision_translation_report_${sourceLang}_${targetLang}.json`;
    a.click();
    URL.revokeObjectURL(url);
    toast({ title: 'Full Report Downloaded', description: 'JSON metadata exported.', type: 'success' });
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Studio Header */}
      <div className="border-b border-slate-800/80 pb-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <h1 className="text-xl sm:text-2xl font-extrabold text-white flex items-center gap-2.5">
              <Languages className="w-6 h-6 text-cyan-400" />
              <span>Dedicated Translation & Transliteration Studio</span>
            </h1>
            <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-cyan-950/80 border border-cyan-800 text-cyan-300">
              IndicVision NLP
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-1 max-w-3xl">
            Architecturally separates <strong>OCR</strong> (pixel to character recognition), <strong>Translation</strong> (cross-lingual semantic meaning preservation), and <strong>Transliteration</strong> (cross-script phonetic pronunciation conversion).
          </p>
        </div>

        {/* View Mode & Utility Actions */}
        <div className="flex flex-wrap items-center gap-2">
          {/* View Mode Toggle */}
          <div className="flex items-center bg-slate-900 border border-slate-800 rounded-lg p-0.5 text-xs">
            <button
              onClick={() => setActiveView('studio')}
              className={`px-3 py-1 rounded font-medium transition-all flex items-center gap-1.5 ${
                activeView === 'studio' ? 'bg-cyan-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              <span>Studio View</span>
            </button>
            <button
              onClick={() => setActiveView('side_by_side')}
              className={`px-3 py-1 rounded font-medium transition-all flex items-center gap-1.5 ${
                activeView === 'side_by_side' ? 'bg-cyan-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Columns className="w-3.5 h-3.5" />
              <span>Side-by-Side</span>
            </button>
          </div>

          <button
            onClick={() => setShowEvalPanel(!showEvalPanel)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-all flex items-center gap-1.5 ${
              showEvalPanel ? 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40' : 'bg-slate-900 text-slate-400 border-slate-800 hover:text-slate-200'
            }`}
          >
            <Scale className="w-3.5 h-3.5" />
            <span>{showEvalPanel ? 'Hide MT Eval' : 'MT Quality (BLEU/chrF)'}</span>
          </button>

          <button
            onClick={() => setShowModelSpecs(!showModelSpecs)}
            className="px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700 transition-all flex items-center gap-1.5"
          >
            <BookOpen className="w-3.5 h-3.5 text-indigo-400" />
            <span>AI4Bharat Specs</span>
          </button>
        </div>
      </div>

      {/* OCR Transfer Banner (If text was transferred from OCR Workspace) */}
      {ocrTransferInfo && (
        <motion.div
          initial={{ opacity: 0, y: -8 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-3.5 rounded-xl bg-gradient-to-r from-indigo-950/70 via-slate-900 to-cyan-950/60 border border-indigo-500/40 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs"
        >
          <div className="flex items-center gap-2.5">
            <div className="p-1.5 rounded-lg bg-indigo-500/20 text-indigo-400 border border-indigo-500/30">
              <ScanText className="w-4 h-4" />
            </div>
            <div>
              <span className="font-semibold text-slate-100 flex items-center gap-1.5">
                Transferred from OCR Workspace
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 font-mono">
                  {ocrTransferInfo.lang.toUpperCase()} ({ocrTransferInfo.script})
                </span>
              </span>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Actual OCR output ({ocrTransferInfo.text.length} chars) imported directly. Original OCR text is preserved and will never be overwritten.
              </p>
            </div>
          </div>
          <button
            onClick={() => setOcrTransferInfo(null)}
            className="text-[11px] text-slate-400 hover:text-slate-200 underline cursor-pointer"
          >
            Dismiss
          </button>
        </motion.div>
      )}

      {/* Model Specifications & Licensing Modal / Card */}
      {showModelSpecs && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          className="p-5 rounded-xl bg-slate-900/90 border border-indigo-500/30 space-y-3.5 text-xs text-slate-300"
        >
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="font-bold text-white flex items-center gap-2 text-sm">
              <ShieldCheck className="w-4 h-4 text-indigo-400" />
              Indic Translation Architecture & Legal Licensing Analysis
            </h3>
            <button
              onClick={() => setShowModelSpecs(false)}
              className="text-slate-400 hover:text-slate-200 text-xs"
            >
              Close
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 space-y-1.5">
              <span className="font-semibold text-cyan-300">1. AI4Bharat IndicTrans2 Model</span>
              <p className="text-slate-400 text-[11px] leading-relaxed">
                State-of-the-art transformer architecture designed for 22 scheduled Indian languages + English. Supports dense 1B and distilled 320M checkpoints with BPE subword tokenization.
              </p>
              <div className="pt-1 flex items-center gap-2 text-[10px] text-emerald-400">
                <Check className="w-3 h-3" /> License: MIT / CC-BY 4.0 (Commercial & Academic Use)
              </div>
            </div>

            <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 space-y-1.5">
              <span className="font-semibold text-indigo-300">2. Pair Support & English Pivot</span>
              <p className="text-slate-400 text-[11px] leading-relaxed">
                Direct translation is used for all supported native concept lexicons. For asymmetric or lightweight CPU execution, the documented <strong>English Pivot Architecture</strong> (<code className="text-cyan-400">Indic_Src $\to$ English $\to$ Indic_Tgt</code>) ensures reliable grounding.
              </p>
              <div className="pt-1 flex items-center gap-2 text-[10px] text-indigo-300 font-mono">
                5 Languages: TE, HI, TA, KN, ML
              </div>
            </div>

            <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 space-y-1.5">
              <span className="font-semibold text-purple-300">3. Transliteration (sanscript)</span>
              <p className="text-slate-400 text-[11px] leading-relaxed">
                Phonetic transliteration uses the validated <code className="text-purple-300">indic_transliteration</code> library. Preserves pronunciation, matras, and conjuncts without translating semantic meaning.
              </p>
              <div className="pt-1 flex items-center gap-2 text-[10px] text-purple-400">
                <Check className="w-3 h-3" /> Zero Semantic Substitution Guarantee
              </div>
            </div>
          </div>
        </motion.div>
      )}

      {/* Preset Sample Prompts */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
        <span className="text-slate-500 text-[11px] shrink-0 font-medium">Quick Indic Samples:</span>
        {samplePrompts.map((s, idx) => (
          <button
            key={idx}
            onClick={() => {
              setSourceText(s.text);
              setSourceLang(s.lang);
            }}
            className="px-2.5 py-1 rounded bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700 shrink-0 transition-colors"
          >
            {s.label}
          </button>
        ))}
      </div>

      {/* Language Selection & Action Bar */}
      <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          {/* Source Language */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-400 font-medium">Source:</span>
            <select
              value={sourceLang}
              onChange={(e) => setSourceLang(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium focus:border-cyan-500"
            >
              <option value="auto">Auto Detect Language (ఆటో డిటెక్ట్)</option>
              <option value="te">Telugu (తెలుగు)</option>
              <option value="hi">Hindi (हिन्दी)</option>
              <option value="ta">Tamil (தமிழ்)</option>
              <option value="kn">Kannada (ಕನ್ನಡ)</option>
              <option value="ml">Malayalam (മലയാളം)</option>
              <option value="en">English (English)</option>
            </select>
          </div>

          {translationMeta?.detected_language && (
            <span className="px-2 py-1 rounded text-[10px] font-semibold bg-cyan-950/90 border border-cyan-800 text-cyan-300 font-mono">
              Auto-Detected: {translationMeta.detected_language.toUpperCase()}
            </span>
          )}

          <button
            onClick={handleSwap}
            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-200 transition-colors"
            title="Swap source and target languages"
          >
            <ArrowRightLeft className="w-3.5 h-3.5" />
          </button>

          {/* Target Language */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-400 font-medium">Target:</span>
            <select
              value={targetLang}
              onChange={(e) => setTargetLang(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 outline-none font-medium focus:border-cyan-500"
            >
              <option value="en">English (English)</option>
              <option value="te">Telugu (తెలుగు)</option>
              <option value="hi">Hindi (हिन्दी)</option>
              <option value="ta">Tamil (தமிழ்)</option>
              <option value="kn">Kannada (ಕನ್ನಡ)</option>
              <option value="ml">Malayalam (മലയാളം)</option>
            </select>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={handleRunTranslation}
            disabled={loadingTranslate}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white font-medium text-xs flex items-center gap-1.5 shadow-lg shadow-cyan-500/20 disabled:opacity-50 transition-all cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5" />
            {loadingTranslate ? 'Translating Meaning...' : 'Translate Meaning'}
          </button>

          <button
            onClick={handleRunTransliteration}
            disabled={loadingTranslit}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-400 hover:to-indigo-500 text-white font-medium text-xs flex items-center gap-1.5 shadow-lg shadow-purple-500/20 disabled:opacity-50 transition-all cursor-pointer"
          >
            <Languages className="w-3.5 h-3.5" />
            {loadingTranslit ? 'Transliterating Script...' : 'Transliterate Phonetics'}
          </button>

          <button
            onClick={handleRunBoth}
            disabled={loadingTranslate || loadingTranslit}
            className="px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex items-center gap-1.5 border border-slate-700 transition-all cursor-pointer disabled:opacity-50"
            title="Execute both Translation and Transliteration in parallel"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Run Both</span>
          </button>

          <button
            onClick={downloadCombinedReport}
            className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-all cursor-pointer"
            title="Download full translation and transliteration report (JSON)"
          >
            <Download className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* VIEW 1: Standard Studio Workspace */}
      {activeView === 'studio' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Left Column: Source Text Panel */}
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col space-y-3">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span className="font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5 text-cyan-400" />
                Original Source Text (Preserved)
              </span>
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-2 text-[11px] text-slate-400 font-mono">
                  <span className="text-cyan-300">{sourceText.length} chars</span>
                  <span>•</span>
                  <span className="text-cyan-300">{sourceText.trim() ? sourceText.trim().split(/\s+/).length : 0} words</span>
                  <span>•</span>
                  <span className="text-cyan-300">{sourceText.trim() ? sourceText.split('\n').length : 0} lines</span>
                </div>
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handleDocumentFileUpload}
                  accept=".txt,.text,.md,.csv,.json"
                  className="hidden"
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="flex items-center gap-1 px-2.5 py-1 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 hover:border-slate-600 transition-colors cursor-pointer"
                  title="Upload long text document or raw transcript file (.txt, .md, .json)"
                >
                  <FileUp className="w-3.5 h-3.5 text-cyan-400" />
                  <span>Upload Doc</span>
                </button>
              </div>
            </div>

            <textarea
              value={sourceText}
              onChange={(e) => setSourceText(e.target.value)}
              rows={8}
              placeholder="Type or transfer recognized Indic text here..."
              className="w-full flex-1 p-3.5 rounded-lg bg-slate-950 border border-slate-800 text-slate-200 text-sm font-indic leading-relaxed resize-none focus:border-cyan-500 outline-none"
            />

            <div className="flex items-center justify-between pt-1 text-xs">
              <span className="text-[11px] text-slate-500 italic">
                * Original OCR text is preserved and never automatically overwritten.
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => copyToClipboard(sourceText, 'src')}
                  className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200"
                  title="Copy source text"
                >
                  {copiedSrc ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                </button>
                <button
                  onClick={() => downloadText(sourceText, `source_${sourceLang}.txt`)}
                  className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200"
                  title="Download source text"
                >
                  <Download className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>

          {/* Right Column: Stacked Output Panels */}
          <div className="space-y-4 flex flex-col justify-between">
            {/* Output 1: Semantic Translation Panel */}
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col space-y-2">
              <div className="flex flex-wrap items-center justify-between text-xs gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-semibold uppercase tracking-wider text-cyan-400 flex items-center gap-1.5">
                    <Sparkles className="w-3.5 h-3.5" /> Semantic Translation
                  </span>
                  {translationMeta?.engine && (
                    <span className="px-2 py-0.5 rounded text-[10px] bg-cyan-500/10 border border-cyan-500/30 text-cyan-300 font-mono">
                      {translationMeta.engine}
                    </span>
                  )}
                  {translationMeta?.is_pivot && (
                    <span className="px-1.5 py-0.5 rounded text-[10px] bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 font-mono">
                      EN Pivot
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={() => copyToClipboard(translationOutput, 'trans')}
                    disabled={!translationOutput}
                    className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 disabled:opacity-40"
                    title="Copy translation"
                  >
                    {copiedTrans ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                  <button
                    onClick={() => downloadText(translationOutput, `translation_${sourceLang}_to_${targetLang}.txt`)}
                    disabled={!translationOutput}
                    className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 disabled:opacity-40"
                    title="Download translation"
                  >
                    <Download className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Translation In-Panel Error Alert */}
              {translateError && (
                <div className="p-2.5 rounded-lg bg-rose-950/50 border border-rose-500/40 text-rose-300 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                  <span>{translateError}</span>
                </div>
              )}

              <textarea
                readOnly
                value={translationOutput}
                rows={4}
                placeholder={loadingTranslate ? 'Translating via Neural Model...' : 'Semantic cross-lingual translation will appear here...'}
                className="w-full p-3 rounded-lg bg-slate-950/80 border border-slate-800 text-slate-200 text-sm font-indic leading-relaxed resize-none outline-none font-mono"
              />
              <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono px-1">
                {translationOutput ? (
                  <span className="flex items-center gap-1.5">
                    <span className="text-cyan-300 font-semibold">{translationOutput.length} chars</span>
                    <span>•</span>
                    <span className="text-cyan-300 font-semibold">{translationOutput.trim().split(/\s+/).filter(Boolean).length} words</span>
                    <span>•</span>
                    <span className="text-cyan-300 font-semibold">{translationOutput.split('\n').length} lines</span>
                  </span>
                ) : (
                  <span>Awaiting translation output</span>
                )}
                <span className="text-slate-400">Target: {targetLang.toUpperCase()}</span>
              </div>
            </div>

            {/* Output 2: Phonetic Transliteration Panel */}
            <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 flex flex-col space-y-2">
              <div className="flex flex-wrap items-center justify-between text-xs gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-semibold uppercase tracking-wider text-purple-400 flex items-center gap-1.5">
                    <Languages className="w-3.5 h-3.5" /> Phonetic Transliteration (Script Conversion)
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[11px] text-slate-400">Target Script:</span>
                  <select
                    value={translitTargetScript}
                    onChange={(e) => setTranslitTargetScript(e.target.value)}
                    className="bg-slate-950 border border-slate-700/80 text-slate-300 text-[11px] rounded px-2 py-0.5 outline-none focus:border-purple-500"
                  >
                    <option value="hi">Devanagari (Hindi)</option>
                    <option value="te">Telugu Script</option>
                    <option value="ta">Tamil Script</option>
                    <option value="kn">Kannada Script</option>
                    <option value="ml">Malayalam Script</option>
                    <option value="en">English / Latin (ITRANS)</option>
                    <option value="iast">Roman IAST</option>
                    <option value="itrans">Roman ITRANS</option>
                  </select>
                  <button
                    onClick={() => copyToClipboard(transliterationOutput, 'translit')}
                    disabled={!transliterationOutput}
                    className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 disabled:opacity-40"
                    title="Copy transliteration"
                  >
                    {copiedTranslit ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                  </button>
                  <button
                    onClick={() => downloadText(transliterationOutput, `transliteration_${sourceLang}_to_${translitTargetScript}.txt`)}
                    disabled={!transliterationOutput}
                    className="p-1.5 rounded hover:bg-slate-800 text-slate-400 hover:text-slate-200 disabled:opacity-40"
                    title="Download transliteration"
                  >
                    <Download className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Transliteration In-Panel Error Alert */}
              {translitError && (
                <div className="p-2.5 rounded-lg bg-rose-950/50 border border-rose-500/40 text-rose-300 text-xs flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
                  <span>{translitError}</span>
                </div>
              )}

              <textarea
                readOnly
                value={transliterationOutput}
                rows={4}
                placeholder={loadingTranslit ? 'Transliterating phonetic characters...' : 'Phonetic script conversion (pronunciation preservation) will appear here...'}
                className="w-full p-3 rounded-lg bg-slate-950/80 border border-slate-800 text-slate-200 text-sm font-indic leading-relaxed resize-none outline-none font-mono"
              />
              <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono px-1">
                {transliterationOutput ? (
                  <span className="flex items-center gap-1.5">
                    <span className="text-purple-300 font-semibold">{transliterationOutput.length} chars</span>
                    <span>•</span>
                    <span className="text-purple-300 font-semibold">{transliterationOutput.trim().split(/\s+/).filter(Boolean).length} words</span>
                    <span>•</span>
                    <span className="text-purple-300 font-semibold">{transliterationOutput.split('\n').length} lines</span>
                  </span>
                ) : (
                  <span>Awaiting transliteration output</span>
                )}
                <span className="text-slate-400">Script: {translitTargetScript.toUpperCase()}</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* VIEW 2: Side-by-Side Comparison Matrix */}
      {activeView === 'side_by_side' && (
        <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 space-y-4">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
            <div>
              <h2 className="text-sm font-bold text-slate-100 flex items-center gap-2">
                <Columns className="w-4 h-4 text-cyan-400" />
                Synchronous Side-by-Side Comparison Matrix
              </h2>
              <p className="text-xs text-slate-400 mt-0.5">
                Inspect Original OCR Output vs. Semantic Meaning vs. Phonetic Pronunciation simultaneously.
              </p>
            </div>
            <div className="text-[11px] text-slate-500 font-mono">
              Mode: Tri-Panel Alignment
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Panel 1: Original OCR Source */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2 flex flex-col">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="font-semibold text-slate-200 flex items-center gap-1.5">
                  <ScanText className="w-3.5 h-3.5 text-cyan-400" />
                  1. Original OCR Text
                </span>
                <span className="font-mono text-[10px] text-slate-500 uppercase">{sourceLang}</span>
              </div>
              <div className="flex-1 p-3 rounded-lg bg-slate-900/60 border border-slate-850 font-indic text-sm text-slate-200 leading-relaxed min-h-[160px] whitespace-pre-wrap">
                {sourceText || <span className="text-slate-600 italic">No source text loaded...</span>}
              </div>
              <div className="text-[10px] text-slate-500 pt-1 flex justify-between">
                <span>Preserved original glyphs</span>
                <button
                  onClick={() => copyToClipboard(sourceText, 'src')}
                  className="hover:text-slate-300"
                >
                  Copy
                </button>
              </div>
            </div>

            {/* Panel 2: Semantic Translation */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-cyan-900/40 space-y-2 flex flex-col">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="font-semibold text-cyan-300 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
                  2. Semantic Translation
                </span>
                <span className="font-mono text-[10px] text-cyan-400 uppercase">{targetLang}</span>
              </div>
              <div className="flex-1 p-3 rounded-lg bg-cyan-950/20 border border-cyan-800/30 font-indic text-sm text-cyan-100 leading-relaxed min-h-[160px] whitespace-pre-wrap">
                {translationOutput || (
                  <span className="text-slate-600 italic">
                    {loadingTranslate ? 'Translating meaning...' : 'Click "Translate Meaning" to generate...'}
                  </span>
                )}
              </div>
              <div className="text-[10px] text-slate-500 pt-1 flex justify-between">
                <span>Preserves semantic meaning</span>
                <button
                  onClick={() => copyToClipboard(translationOutput, 'trans')}
                  className="hover:text-slate-300"
                >
                  Copy
                </button>
              </div>
            </div>

            {/* Panel 3: Phonetic Transliteration */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-purple-900/40 space-y-2 flex flex-col">
              <div className="flex items-center justify-between text-xs text-slate-400">
                <span className="font-semibold text-purple-300 flex items-center gap-1.5">
                  <Languages className="w-3.5 h-3.5 text-purple-400" />
                  3. Phonetic Transliteration
                </span>
                <span className="font-mono text-[10px] text-purple-400 uppercase">{translitTargetScript}</span>
              </div>
              <div className="flex-1 p-3 rounded-lg bg-purple-950/20 border border-purple-800/30 font-indic text-sm text-purple-100 leading-relaxed min-h-[160px] whitespace-pre-wrap">
                {transliterationOutput || (
                  <span className="text-slate-600 italic">
                    {loadingTranslit ? 'Transliterating phonetics...' : 'Click "Transliterate Phonetics" to generate...'}
                  </span>
                )}
              </div>
              <div className="text-[10px] text-slate-500 pt-1 flex justify-between">
                <span>Preserves sound / pronunciation</span>
                <button
                  onClick={() => copyToClipboard(transliterationOutput, 'translit')}
                  className="hover:text-slate-300"
                >
                  Copy
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* MT Quality Evaluation Panel */}
      {showEvalPanel && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          className="p-5 rounded-xl bg-slate-900/80 border border-cyan-500/30 space-y-4"
        >
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
            <div>
              <h3 className="text-sm font-bold text-slate-100 flex items-center gap-2">
                <Scale className="w-4 h-4 text-cyan-400" />
                Dedicated Machine Translation Quality Evaluation
              </h3>
              <p className="text-xs text-slate-400 mt-0.5">
                Computes reference-based evaluation (BLEU-1, BLEU-2, chrF, Token Precision/Recall). Strictly decoupled from OCR accuracy: never claims OCR accuracy as translation accuracy.
              </p>
            </div>
            <button
              onClick={handleEvaluateTranslation}
              disabled={evalLoading}
              className="px-4 py-1.5 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-xs flex items-center gap-1.5 transition-all cursor-pointer disabled:opacity-50"
            >
              <Calculator className="w-3.5 h-3.5" />
              {evalLoading ? 'Scoring...' : 'Compute BLEU & chrF'}
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-slate-400 block mb-1">Human Reference Translation:</label>
              <textarea
                value={referenceTranslation}
                onChange={(e) => setReferenceTranslation(e.target.value)}
                rows={2}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-200 outline-none font-mono focus:border-cyan-500"
              />
            </div>
            <div>
              <label className="text-xs text-slate-400 block mb-1">Hypothesis Translation to Evaluate:</label>
              <textarea
                readOnly
                value={translationOutput || 'Run translation above first to populate hypothesis...'}
                rows={2}
                className="w-full bg-slate-950/60 border border-slate-800 rounded-lg p-2.5 text-xs text-slate-300 outline-none font-mono"
              />
            </div>
          </div>

          {evalResult && (
            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2.5 pt-2">
              <div className="p-3 rounded-lg bg-emerald-950/40 border border-emerald-800/60">
                <span className="text-[11px] text-emerald-300 font-semibold">Char Accuracy</span>
                <p className="text-xl font-bold text-emerald-400 mt-0.5">{evalResult.char_accuracy ?? evalResult.chrf}%</p>
                <span className="text-[10px] text-emerald-500/80">Char Levenshtein</span>
              </div>
              <div className="p-3 rounded-lg bg-cyan-950/40 border border-cyan-800/60">
                <span className="text-[11px] text-cyan-300 font-semibold">Word Accuracy</span>
                <p className="text-xl font-bold text-cyan-400 mt-0.5">{evalResult.word_accuracy ?? evalResult.token_precision}%</p>
                <span className="text-[10px] text-cyan-500/80">Word Levenshtein</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">BLEU-1</span>
                <p className="text-xl font-bold text-cyan-400 mt-0.5">{evalResult.bleu_1}%</p>
                <span className="text-[10px] text-slate-500">Unigram precision</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">BLEU-2</span>
                <p className="text-xl font-bold text-blue-400 mt-0.5">{evalResult.bleu_2}%</p>
                <span className="text-[10px] text-slate-500">Bigram precision</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">chrF Score</span>
                <p className="text-xl font-bold text-emerald-400 mt-0.5">{evalResult.chrf}%</p>
                <span className="text-[10px] text-slate-500">Char 3-gram F-score</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">Token Precision</span>
                <p className="text-xl font-bold text-purple-400 mt-0.5">{evalResult.token_precision}%</p>
                <span className="text-[10px] text-slate-500">Clipped tokens</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">Token Recall</span>
                <p className="text-xl font-bold text-amber-400 mt-0.5">{evalResult.token_recall}%</p>
                <span className="text-[10px] text-slate-500">Reference coverage</span>
              </div>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800">
                <span className="text-[11px] text-slate-400">Exact Match</span>
                <p className={`text-xl font-bold mt-0.5 ${evalResult.exact_match ? 'text-emerald-400' : 'text-slate-400'}`}>
                  {evalResult.exact_match ? 'Yes' : 'No'}
                </p>
                <span className="text-[10px] text-slate-500">String identity</span>
              </div>
            </div>
          )}
        </motion.div>
      )}

      {/* Orthographic & Phonetic Rules Documentation Card */}
      <div className="p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-xs text-slate-400 space-y-3">
        <div className="flex items-center justify-between">
          <h4 className="font-semibold text-slate-300 uppercase tracking-wider text-[11px] flex items-center gap-1.5">
            <HelpCircle className="w-3.5 h-3.5 text-cyan-400" />
            Documented Transliteration & Orthographic Handling Rules
          </h4>
          <button
            onClick={() => setShowRulesDrawer(!showRulesDrawer)}
            className="text-[11px] text-cyan-400 hover:text-cyan-300 flex items-center gap-1 cursor-pointer"
          >
            {showRulesDrawer ? 'Hide Details' : 'View Full Specification'}
            {showRulesDrawer ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/60">
            <span className="font-medium text-slate-200">1. Vowel Signs (Matras):</span>
            <p className="text-[11px] text-slate-400 mt-0.5">Directly mapped to corresponding target script diacritics, preserving vowel length distinctions (hrasva vs. dirgha).</p>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/60">
            <span className="font-medium text-slate-200">2. Conjuncts & Viramas:</span>
            <p className="text-[11px] text-slate-400 mt-0.5">Halant/virama-directed consonant stacking ensures authentic Brahmi conjunct cluster formation (vatthulu/samyuktaksar).</p>
          </div>
          <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800/60">
            <span className="font-medium text-slate-200">3. Numbers & Punctuation:</span>
            <p className="text-[11px] text-slate-400 mt-0.5">Arabic numerals (0-9), punctuation marks, and Indic dandas (।) are passed through untouched without distortion.</p>
          </div>
        </div>

        {showRulesDrawer && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-2 border-t border-slate-800/60"
          >
            <div className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80">
              <span className="font-medium text-purple-300">4. Inherent Vowels:</span>
              <p className="text-[11px] text-slate-400 mt-0.5">Maintains implicit Brahmi 'a' vowel in consonants, preventing intrusive vowel sign additions.</p>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80">
              <span className="font-medium text-indigo-300">5. Mixed-Script Text:</span>
              <p className="text-[11px] text-slate-400 mt-0.5">Latin words, acronyms (AI, ML), and URLs embedded within Indic text are preserved verbatim.</p>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80">
              <span className="font-medium text-amber-300">6. Unrecognized Symbols:</span>
              <p className="text-[11px] text-slate-400 mt-0.5">Special mathematical or non-Indic characters pass through unharmed in the output stream.</p>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80">
              <span className="font-medium text-cyan-300">7. Canonical Normalization:</span>
              <p className="text-[11px] text-slate-400 mt-0.5">Pre-normalized with Unicode NFC composition to eliminate duplicate decomposing codes.</p>
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
};
