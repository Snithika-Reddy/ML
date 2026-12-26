import React, { useState } from 'react';
import { Globe2, ArrowRight, Copy, Check, Sparkles } from 'lucide-react';
import { api } from '../services/api';

export const TranslationPage: React.FC = () => {
  const [sourceLang, setSourceLang] = useState<string>('auto');
  const [targetLang, setTargetLang] = useState<string>('en');
  const [inputText, setInputText] = useState<string>('స్వాగతం, ఇండిక్ విజన్ ప్లాట్‌ఫారమ్‌కు.');
  const [outputText, setOutputText] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [copied, setCopied] = useState<boolean>(false);
  const [engineUsed, setEngineUsed] = useState<string>('');
  const [detectedLang, setDetectedLang] = useState<string | null>(null);

  const languages = [
    { id: 'auto', label: 'Auto Detect Language (ఆటో డిటెక్ట్)' },
    { id: 'te', label: 'Telugu (తెలుగు)' },
    { id: 'hi', label: 'Hindi (हिन्दी)' },
    { id: 'ta', label: 'Tamil (தமிழ்)' },
    { id: 'kn', label: 'Kannada (ಕನ್ನಡ)' },
    { id: 'ml', label: 'Malayalam (മലയാളം)' },
    { id: 'en', label: 'English (English)' },
  ];

  const targetLanguages = [
    { id: 'en', label: 'English (English)' },
    { id: 'hi', label: 'Hindi (हिन्दी)' },
    { id: 'te', label: 'Telugu (తెలుగు)' },
    { id: 'ta', label: 'Tamil (தமிழ்)' },
    { id: 'kn', label: 'Kannada (ಕನ್ನಡ)' },
    { id: 'ml', label: 'Malayalam (മലയാളം)' },
  ];

  const handleTranslate = async () => {
    if (!inputText.trim()) return;
    setLoading(true);
    try {
      const res = await api.translate({
        text: inputText,
        source_lang: sourceLang,
        target_lang: targetLang,
      });
      setOutputText(res.translated_text);
      setEngineUsed(res.engine);
      setDetectedLang(res.detected_language || res.source_lang);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (outputText) {
      navigator.clipboard.writeText(outputText);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-5 shadow-xl">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          <Globe2 className="w-5 h-5 text-teal-400" />
          Multilingual Indic Translation Hub
        </h2>
        <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
          Translates extracted Indic document text into English or across Indian regional languages.
        </p>
      </div>

      {/* Language Bar */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center gap-3">
          <div>
            <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wide mb-1">
              Source Language
            </label>
            <select
              value={sourceLang}
              onChange={(e) => setSourceLang(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs outline-none"
            >
              {languages.map((l) => (
                <option key={l.id} value={l.id}>{l.label}</option>
              ))}
            </select>
          </div>

          <ArrowRight className="w-4 h-4 text-slate-600 mt-4" />

          <div>
            <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wide mb-1">
              Target Language
            </label>
            <select
              value={targetLang}
              onChange={(e) => setTargetLang(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs outline-none"
            >
              {targetLanguages.map((l) => (
                <option key={l.id} value={l.id}>{l.label}</option>
              ))}
            </select>
          </div>

          {detectedLang && (
            <div className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-teal-950/70 border border-teal-700/60 text-teal-300 text-xs mt-4">
              <span className="text-[10px] uppercase font-bold text-teal-400">Auto-Detected:</span>
              <span className="font-semibold uppercase">{detectedLang}</span>
            </div>
          )}
        </div>

        <button
          onClick={handleTranslate}
          disabled={loading || !inputText.trim()}
          className="px-5 py-2 rounded-xl bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white text-xs font-bold shadow-lg shadow-teal-500/20 cursor-pointer flex items-center gap-2"
        >
          <Sparkles className="w-4 h-4" />
          <span>{loading ? 'Translating...' : 'Translate Text'}</span>
        </button>
      </div>

      {/* Panes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Source */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 shadow-xl flex flex-col">
          <div className="flex items-center justify-between mb-2">
            <label className="text-xs font-semibold text-slate-300 uppercase tracking-wide">
              Input Text
            </label>
            <span className="text-[10px] text-slate-500 font-mono">
              {inputText.length} chars • {inputText.split(/\s+/).filter(Boolean).length} words
            </span>
          </div>
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            rows={8}
            className="w-full flex-1 bg-slate-950 border border-slate-800 rounded-xl p-3 text-base font-indic text-slate-100 outline-none resize-none"
            placeholder="Type or paste text to translate..."
          />
        </div>

        {/* Translation Output */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 shadow-xl flex flex-col">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <label className="text-xs font-semibold text-teal-400 uppercase tracking-wide">
                Translated Result
              </label>
              {detectedLang && (
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-teal-950 text-teal-300 border border-teal-800 font-mono">
                  {detectedLang.toUpperCase()} &rarr; {targetLang.toUpperCase()}
                </span>
              )}
            </div>
            {outputText && (
              <button
                onClick={handleCopy}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs flex items-center gap-1 cursor-pointer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              </button>
            )}
          </div>
          <div className="w-full flex-1 bg-slate-950 border border-slate-800 rounded-xl p-3 text-base font-indic text-slate-100 min-h-[200px] overflow-auto whitespace-pre-wrap">
            {outputText || <span className="text-slate-600 text-xs italic">Translation appears here...</span>}
          </div>
          {outputText && (
            <div className="mt-2 pt-2 border-t border-slate-800/80 flex items-center justify-between text-[11px] text-slate-400">
              <span className="font-mono">
                Tokens: {outputText.split(/\s+/).filter(Boolean).length} words • {outputText.length} chars
              </span>
              {engineUsed && (
                <span className="text-slate-500">
                  Engine: <span className="text-slate-400 font-mono">{engineUsed}</span>
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
