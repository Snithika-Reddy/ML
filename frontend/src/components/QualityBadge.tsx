import React from 'react';
import type { ImageDiagnostics } from '../types';
import { AlertCircle, CheckCircle2, AlertTriangle, Eye, Gauge, Compass, SunMedium, Scaling, Info } from 'lucide-react';

interface QualityBadgeProps {
  diagnostics: ImageDiagnostics | null;
}

export const QualityBadge: React.FC<QualityBadgeProps> = ({ diagnostics }) => {
  if (!diagnostics) return null;

  const isCrisp = diagnostics.blur_assessment === 'crisp';
  const isOptimalContrast = diagnostics.contrast_assessment === 'optimal';
  const hasSkew = Math.abs(diagnostics.estimated_skew_degrees) > 2.0;

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-4 shadow-xl space-y-3">
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-semibold text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
          <Eye className="w-3.5 h-3.5 text-cyan-400" />
          Image Quality Assessment
        </h4>
        <div className="flex items-center gap-2">
          {diagnostics.resolution_megapixels !== undefined && (
            <span className="text-[10px] font-mono text-slate-400 bg-slate-950 px-2 py-0.5 rounded border border-slate-800">
              {diagnostics.image_width_px}×{diagnostics.image_height_px} ({diagnostics.resolution_megapixels.toFixed(2)} MP)
            </span>
          )}
          <span
            className={`px-2 py-0.5 rounded text-[11px] font-medium border ${
              diagnostics.is_suitable_for_ocr
                ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                : 'bg-rose-500/10 text-rose-400 border-rose-500/30'
            }`}
          >
            {diagnostics.is_suitable_for_ocr ? 'OCR Favorable' : 'Degraded Signal'}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5 text-xs">
        {/* Sharpness / Blur */}
        <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800/80">
          <div className="text-slate-400 flex items-center justify-between text-[11px]">
            <span>Sharpness</span>
            <Gauge className="w-3 h-3 text-slate-500" />
          </div>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="font-mono font-bold text-white text-sm">
              {Math.round(diagnostics.blur_laplacian_var)}
            </span>
            <span className="text-[10px] text-slate-500">Var(∇²)</span>
          </div>
          <div className="mt-1 flex items-center gap-1 text-[10px]">
            {isCrisp ? (
              <span className="text-emerald-400 flex items-center gap-0.5">
                <CheckCircle2 className="w-2.5 h-2.5" /> Crisp
              </span>
            ) : (
              <span className="text-amber-400 flex items-center gap-0.5">
                <AlertTriangle className="w-2.5 h-2.5" /> {diagnostics.blur_assessment}
              </span>
            )}
          </div>
        </div>

        {/* Dynamic Range / Contrast */}
        <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800/80">
          <div className="text-slate-400 flex items-center justify-between text-[11px]">
            <span>Contrast</span>
            <Eye className="w-3 h-3 text-slate-500" />
          </div>
          <div className="mt-1 font-mono font-bold text-white text-sm">
            {diagnostics.contrast_score.toFixed(1)} <span className="text-[10px] text-slate-500 font-normal">/ 100</span>
          </div>
          <div className="mt-1 text-[10px]">
            {isOptimalContrast ? (
              <span className="text-emerald-400 flex items-center gap-0.5">
                <CheckCircle2 className="w-2.5 h-2.5" /> Optimal
              </span>
            ) : (
              <span className="text-amber-400 flex items-center gap-0.5">
                <AlertTriangle className="w-2.5 h-2.5" /> {diagnostics.contrast_assessment}
              </span>
            )}
          </div>
        </div>

        {/* Brightness */}
        <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800/80">
          <div className="text-slate-400 flex items-center justify-between text-[11px]">
            <span>Brightness</span>
            <SunMedium className="w-3 h-3 text-slate-500" />
          </div>
          <div className="mt-1 font-mono font-bold text-white text-sm">
            {diagnostics.brightness_mean !== undefined ? Math.round(diagnostics.brightness_mean) : 128} <span className="text-[10px] text-slate-500 font-normal">/ 255</span>
          </div>
          <div className="mt-1 text-[10px] text-slate-400">
            {diagnostics.brightness_mean && diagnostics.brightness_mean < 70
              ? 'Underexposed'
              : diagnostics.brightness_mean && diagnostics.brightness_mean > 215
              ? 'Overexposed'
              : 'Balanced'}
          </div>
        </div>

        {/* Estimated Skew */}
        <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800/80">
          <div className="text-slate-400 flex items-center justify-between text-[11px]">
            <span>Est. Skew</span>
            <Compass className="w-3 h-3 text-slate-500" />
          </div>
          <div className="mt-1 font-mono font-bold text-white text-sm">
            {diagnostics.estimated_skew_degrees > 0 ? '+' : ''}
            {diagnostics.estimated_skew_degrees.toFixed(1)}°
          </div>
          <div className="mt-1 text-[10px]">
            {hasSkew ? (
              <span className="text-amber-400 flex items-center gap-0.5">
                <AlertTriangle className="w-2.5 h-2.5" /> Auto-Deskewed
              </span>
            ) : (
              <span className="text-emerald-400 flex items-center gap-0.5">
                <CheckCircle2 className="w-2.5 h-2.5" /> Aligned
              </span>
            )}
          </div>
        </div>

        {/* Resolution / Glyphs */}
        <div className="bg-slate-950/70 p-2.5 rounded-lg border border-slate-800/80">
          <div className="text-slate-400 flex items-center justify-between text-[11px]">
            <span>Glyph Scale</span>
            <Scaling className="w-3 h-3 text-slate-500" />
          </div>
          <div className="mt-1 font-mono font-bold text-white text-sm">
            {Math.round(diagnostics.estimated_avg_char_height_px)} px
          </div>
          <div className="mt-1 text-[10px] text-slate-400 capitalize">
            {diagnostics.resolution_assessment}
          </div>
        </div>
      </div>

      {/* Diagnostic Disclaimer Notice */}
      <div className="text-[10px] text-slate-400 bg-slate-950/80 border border-slate-800/90 px-3 py-1.5 rounded-lg flex items-center gap-1.5">
        <Info className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
        <span>
          <strong>Diagnostic Indicators:</strong> These visual metrics estimate input scan clarity and skew alignment. They serve as diagnostic aids and do not represent guaranteed predictions of recognition accuracy.
        </span>
      </div>

      {diagnostics.warnings && diagnostics.warnings.length > 0 && (
        <div className="text-[11px] text-amber-300 bg-amber-500/10 border border-amber-500/20 px-2.5 py-1.5 rounded-lg flex items-center gap-1.5">
          <AlertCircle className="w-3.5 h-3.5 shrink-0" />
          <span>{diagnostics.warnings.join(' • ')}</span>
        </div>
      )}
    </div>
  );
};
