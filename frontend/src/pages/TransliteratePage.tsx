import React, { useState } from 'react';
import { Languages, ArrowRight, Copy, Check, Sparkles } from 'lucide-react';
import { api } from '../services/api';

export const TransliteratePage: React.FC = () => {
  const [sourceScript, setSourceScript] = useState<string>('telugu');
  const [targetScript, setTargetScript] = useState<string>('devanagari');
  const [inputText, setInputText] = useState<string>('నమస్కారము, భారతదేశం నా మాతృభూమి.');
  const [outputText, setOutputText] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [copied, setCopied] = useState<boolean>(false);

  const scripts = [
    { id: 'telugu', label: 'Telugu (తెలుగు)' },
    { id: 'devanagari', label: 'Devanagari / Hindi (हिन्दी)' },
    { id: 'tamil', label: 'Tamil (தமிழ்)' },
    { id: 'kannada', label: 'Kannada (ಕನ್ನಡ)' },
    { id: 'malayalam', label: 'Malayalam (മലയാളം)' },
    { id: 'iast', label: 'Latin / ISO 15919 (IAST Phonetic)' },
  ];

  const handleTransliterate = async () => {
    if (!inputText.trim()) return;
    setLoading(true);
    try {
      const res = await api.transliterate({
        text: inputText,
        source_script: sourceScript,
        target_script: targetScript,
      });
      setOutputText(res.transliterated_text);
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
          <Languages className="w-5 h-5 text-indigo-400" />
          Indic Cross-Script Transliteration Studio
        </h2>
        <p className="text-xs text-slate-400 mt-1 max-w-2xl leading-relaxed">
          Phonetically maps characters between Brahmi-derived scripts preserving authentic Indian phonetic pronunciation across 
          Telugu, Hindi (Devanagari), Tamil, Kannada, Malayalam, and Latin ISO 15919.
        </p>
      </div>

      {/* Script Selection Bar */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 shadow-xl">
        <div className="flex items-center gap-3">
          <div>
            <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wide mb-1">
              Source Script
            </label>
            <select
              value={sourceScript}
              onChange={(e) => setSourceScript(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs outline-none"
            >
              {scripts.map((s) => (
                <option key={s.id} value={s.id}>{s.label}</option>
              ))}
            </select>
          </div>

          <ArrowRight className="w-4 h-4 text-slate-600 mt-4" />

          <div>
            <label className="block text-[11px] font-semibold text-slate-400 uppercase tracking-wide mb-1">
              Target Script
            </label>
            <select
              value={targetScript}
              onChange={(e) => setTargetScript(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-white rounded-lg px-3 py-1.5 text-xs outline-none"
            >
              {scripts.map((s) => (
                <option key={s.id} value={s.id}>{s.label}</option>
              ))}
            </select>
          </div>
        </div>

        <button
          onClick={handleTransliterate}
          disabled={loading || !inputText.trim()}
          className="px-5 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-500 hover:to-blue-500 text-white text-xs font-bold shadow-lg shadow-indigo-500/20 cursor-pointer flex items-center gap-2"
        >
          <Sparkles className="w-4 h-4" />
          <span>{loading ? 'Transliterating...' : 'Transliterate'}</span>
        </button>
      </div>

      {/* Side by Side Conversion Panes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Input */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 shadow-xl flex flex-col">
          <label className="text-xs font-semibold text-slate-300 uppercase tracking-wide mb-2 block">
            Source Text
          </label>
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            rows={8}
            className="w-full flex-1 bg-slate-950 border border-slate-800 rounded-xl p-3 text-base font-indic text-slate-100 outline-none resize-none"
            placeholder="Type or paste Indic text here..."
          />
        </div>

        {/* Output */}
        <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-4 shadow-xl flex flex-col">
          <div className="flex items-center justify-between mb-2">
            <label className="text-xs font-semibold text-indigo-400 uppercase tracking-wide">
              Transliterated Output
            </label>
            {outputText && (
              <button
                onClick={handleCopy}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs flex items-center gap-1"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              </button>
            )}
          </div>
          <div className="w-full flex-1 bg-slate-950 border border-slate-800 rounded-xl p-3 text-base font-indic text-slate-100 min-h-[200px] overflow-auto whitespace-pre-wrap">
            {outputText || <span className="text-slate-600 text-xs italic">Output appears here...</span>}
          </div>
        </div>
      </div>
    </div>
  );
};
