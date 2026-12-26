import React, { useRef, useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  PenTool,
  RotateCcw,
  Trash2,
  Download,
  Sparkles,
  Layers,
  Palette,
  Maximize2,
  CheckCircle2,
  FileText,
  ScanText,
  X,
  Type
} from 'lucide-react';
import { useToast } from './Toast';

interface HandwritingPadProps {
  onRecognize: (file: File) => void;
  onClose?: () => void;
  isModal?: boolean;
}

interface StrokePoint {
  x: number;
  y: number;
}

export const HandwritingPad: React.FC<HandwritingPadProps> = ({
  onRecognize,
  onClose,
  isModal = false,
}) => {
  const { toast } = useToast();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [isDrawing, setIsDrawing] = useState(false);
  const [brushSize, setBrushSize] = useState<number>(6);
  const [brushColor, setBrushColor] = useState<string>('#0f172a'); // Default India Black
  const [paperStyle, setPaperStyle] = useState<'lined' | 'grid' | 'blank'>('blank');
  const [history, setHistory] = useState<ImageData[]>([]);
  const [hasDrawn, setHasDrawn] = useState<boolean>(false);

  // Initialize and redraw background
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Set internal resolution
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);

    drawBackground(ctx, rect.width, rect.height, paperStyle);
    saveState();
  }, []);

  // Redraw when paper style changes (if canvas is fresh or user switches)
  const drawBackground = (
    ctx: CanvasRenderingContext2D,
    w: number,
    h: number,
    style: 'lined' | 'grid' | 'blank'
  ) => {
    // Fill white paper background (optimal for OCR neural networks)
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, w, h);

    if (style === 'lined') {
      ctx.strokeStyle = '#e2e8f0'; // Subtle slate-200 lines
      ctx.lineWidth = 1;
      const lineHeight = 36;
      for (let y = lineHeight; y < h; y += lineHeight) {
        ctx.beginPath();
        ctx.moveTo(10, y);
        ctx.lineTo(w - 10, y);
        ctx.stroke();
      }
      // Red margin line on the left
      ctx.strokeStyle = '#fca5a5'; // Red-300
      ctx.beginPath();
      ctx.moveTo(40, 0);
      ctx.lineTo(40, h);
      ctx.stroke();
    } else if (style === 'grid') {
      ctx.strokeStyle = '#f1f5f9'; // Very light grid
      ctx.lineWidth = 1;
      const gridSize = 24;
      for (let x = 0; x < w; x += gridSize) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = 0; y < h; y += gridSize) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }
    }
  };

  const saveState = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const imgData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    setHistory((prev) => [...prev.slice(-15), imgData]); // Keep last 15 states
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.setPointerCapture(e.pointerId);

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.strokeStyle = brushColor;
    ctx.lineWidth = brushSize;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    setIsDrawing(true);
    setHasDrawn(true);
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!isDrawing) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    ctx.lineTo(x, y);
    ctx.stroke();
  };

  const handlePointerUp = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!isDrawing) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.releasePointerCapture(e.pointerId);
    setIsDrawing(false);
    saveState();
  };

  const handleUndo = () => {
    if (history.length <= 1) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const newHistory = [...history];
    newHistory.pop(); // Remove current state
    const previousState = newHistory[newHistory.length - 1];
    if (previousState) {
      ctx.putImageData(previousState, 0, 0);
      setHistory(newHistory);
      if (newHistory.length <= 1) {
        setHasDrawn(false);
      }
    }
  };

  const handleClear = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const rect = canvas.getBoundingClientRect();
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.restore();

    drawBackground(ctx, rect.width, rect.height, paperStyle);
    setHistory([]);
    saveState();
    setHasDrawn(false);
    toast({ title: 'Canvas Cleared', description: 'Fresh sheet ready for handwriting.', type: 'info' });
  };

  // Stamp a sample Indic handwritten phrase onto the canvas
  const handleStampSample = (text: string, label: string) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const rect = canvas.getBoundingClientRect();

    // Clear and redraw background
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.restore();
    drawBackground(ctx, rect.width, rect.height, paperStyle);

    // Render cursive/handwritten Indic text in dark ink
    ctx.font = 'bold 44px "Nirmala UI", "Gautami", "Mangal", sans-serif';
    ctx.fillStyle = brushColor;
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'center';

    // Draw text with a subtle calligraphic handwriting touch
    const centerX = rect.width / 2;
    const centerY = rect.height / 2;

    // Slight slant to simulate handwriting
    ctx.save();
    ctx.translate(centerX, centerY);
    ctx.rotate(-0.02); // -1.1 degree handwriting slant
    ctx.fillText(text, 0, 0);
    ctx.restore();

    saveState();
    setHasDrawn(true);
    toast({
      title: `Sample Stamped: ${label}`,
      description: `Rendered "${text}" on pad. Click "Recognize Handwriting" to test OCR.`,
      type: 'success',
    });
  };

  const handleRecognize = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    // Create an offscreen export canvas to guarantee pure white background and clean ink strokes
    const offscreen = document.createElement('canvas');
    offscreen.width = canvas.width;
    offscreen.height = canvas.height;
    const offCtx = offscreen.getContext('2d');
    if (!offCtx) return;

    // Fill white
    offCtx.fillStyle = '#ffffff';
    offCtx.fillRect(0, 0, offscreen.width, offscreen.height);

    const ctx = canvas.getContext('2d');
    if (ctx) {
      const srcData = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const dstData = offCtx.getImageData(0, 0, canvas.width, canvas.height);
      const srcPixels = srcData.data;
      const dstPixels = dstData.data;

      for (let i = 0; i < srcPixels.length; i += 4) {
        const r = srcPixels[i];
        const g = srcPixels[i + 1];
        const b = srcPixels[i + 2];
        const a = srcPixels[i + 3];

        if (paperStyle === 'blank') {
          dstPixels[i] = r;
          dstPixels[i + 1] = g;
          dstPixels[i + 2] = b;
          dstPixels[i + 3] = a;
        } else {
          // Remove ruling lines and margin line: slate-200 and red-300 lines
          const isSlateLine = r > 215 && g > 220 && b > 230;
          const isRedMargin = r > 240 && g > 150 && g < 185 && b > 150 && b < 185;
          const isPureWhite = r > 250 && g > 250 && b > 250;

          if (isSlateLine || isRedMargin || isPureWhite) {
            dstPixels[i] = 255;
            dstPixels[i + 1] = 255;
            dstPixels[i + 2] = 255;
            dstPixels[i + 3] = 255;
          } else {
            dstPixels[i] = r;
            dstPixels[i + 1] = g;
            dstPixels[i + 2] = b;
            dstPixels[i + 3] = a;
          }
        }
      }
      offCtx.putImageData(dstData, 0, 0);
    }

    offscreen.toBlob((blob) => {
      if (!blob) {
        toast({ title: 'Export failed', description: 'Could not capture canvas data.', type: 'error' });
        return;
      }
      const file = new File([blob], `handwritten_${Date.now()}.png`, { type: 'image/png' });
      onRecognize(file);
      if (onClose) onClose();
    }, 'image/png');
  };

  const handleDownload = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const url = canvas.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url;
    a.download = `indic_handwritten_${Date.now()}.png`;
    a.click();
    toast({ title: 'Saved to Downloads', description: 'Handwritten image saved.', type: 'success' });
  };

  const containerContent = (
    <div className="bg-slate-950 border border-slate-800 rounded-2xl shadow-2xl overflow-hidden flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 border-b border-slate-800/80 bg-slate-900/60">
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 rounded-lg bg-cyan-950 border border-cyan-800/60 text-cyan-400">
            <PenTool className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2">
              <span>Interactive Indic Handwriting Pad</span>
              <span className="px-1.5 py-0.5 text-[10px] font-mono font-semibold rounded bg-cyan-950 text-cyan-300 border border-cyan-800">
                Stylus / Touch / Mouse
              </span>
            </h3>
            <p className="text-[11px] text-slate-400">
              Draw Telugu, Hindi, Tamil, Kannada, or Malayalam script characters & words
            </p>
          </div>
        </div>

        {isModal && onClose && (
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Main Canvas Area */}
      <div className="p-4 bg-slate-900/40 space-y-3 flex-1 flex flex-col">
        {/* Canvas Frame */}
        <div className="relative rounded-xl border-2 border-slate-700/80 shadow-inner overflow-hidden bg-white cursor-crosshair select-none flex-1 min-h-[300px]">
          <canvas
            ref={canvasRef}
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerCancel={handlePointerUp}
            className="w-full h-full block touch-none"
            style={{ width: '100%', height: '320px' }}
          />

          {!hasDrawn && (
            <div className="absolute inset-0 pointer-events-none flex flex-col items-center justify-center text-slate-400/70 select-none">
              <PenTool className="w-8 h-8 mb-2 opacity-50" />
              <p className="text-xs font-medium">Draw Indic letters or words here using pen/touch/mouse</p>
              <p className="text-[10px] opacity-70">or click a preset below to instantly stamp sample handwriting</p>
            </div>
          )}
        </div>

        {/* Toolbar Controls */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1 border-t border-slate-800/60 text-xs">
          {/* Left: Pen Width & Ink Color */}
          <div className="flex flex-wrap items-center gap-3">
            {/* Pen Sizes */}
            <div className="flex items-center gap-1.5 bg-slate-900 px-2.5 py-1 rounded-lg border border-slate-800">
              <span className="text-[11px] text-slate-400 font-semibold mr-1">Stroke:</span>
              {[
                { size: 3, label: 'Fine' },
                { size: 6, label: 'Medium' },
                { size: 10, label: 'Broad' },
                { size: 16, label: 'Marker' },
              ].map((b) => (
                <button
                  key={b.size}
                  onClick={() => setBrushSize(b.size)}
                  className={`px-2 py-0.5 rounded text-[11px] font-medium transition-colors ${
                    brushSize === b.size
                      ? 'bg-cyan-600 text-white font-bold'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800'
                  }`}
                >
                  {b.label}
                </button>
              ))}
            </div>

            {/* Ink Colors */}
            <div className="flex items-center gap-1 bg-slate-900 px-2.5 py-1 rounded-lg border border-slate-800">
              <span className="text-[11px] text-slate-400 font-semibold mr-1">Ink:</span>
              {[
                { color: '#0f172a', label: 'Black' },
                { color: '#1d4ed8', label: 'Royal Blue' },
                { color: '#15803d', label: 'Green' },
                { color: '#b91c1c', label: 'Red' },
              ].map((c) => (
                <button
                  key={c.color}
                  onClick={() => setBrushColor(c.color)}
                  style={{ backgroundColor: c.color }}
                  title={c.label}
                  className={`w-4 h-4 rounded-full border transition-transform ${
                    brushColor === c.color ? 'scale-125 border-white ring-2 ring-cyan-500' : 'border-transparent'
                  }`}
                />
              ))}
            </div>

            {/* Paper Sheet Style */}
            <div className="flex items-center gap-1 bg-slate-900 px-2.5 py-1 rounded-lg border border-slate-800">
              <span className="text-[11px] text-slate-400 font-semibold mr-1">Paper:</span>
              {(['lined', 'grid', 'blank'] as const).map((style) => (
                <button
                  key={style}
                  onClick={() => {
                    setPaperStyle(style);
                    const canvas = canvasRef.current;
                    if (canvas) {
                      const ctx = canvas.getContext('2d');
                      if (ctx) {
                        const rect = canvas.getBoundingClientRect();
                        drawBackground(ctx, rect.width, rect.height, style);
                      }
                    }
                  }}
                  className={`px-2 py-0.5 rounded text-[11px] capitalize transition-colors ${
                    paperStyle === style
                      ? 'bg-slate-800 text-cyan-300 font-semibold'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {style}
                </button>
              ))}
            </div>
          </div>

          {/* Right: Actions */}
          <div className="flex items-center gap-2">
            <button
              onClick={handleUndo}
              disabled={history.length <= 1}
              className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs disabled:opacity-40 transition-colors"
              title="Undo last stroke"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Undo</span>
            </button>

            <button
              onClick={handleClear}
              className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-rose-950/60 hover:text-rose-300 text-slate-300 text-xs border border-slate-700 hover:border-rose-800 transition-colors"
              title="Clear drawing"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear</span>
            </button>

            <button
              onClick={handleDownload}
              className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors"
              title="Download image"
            >
              <Download className="w-3.5 h-3.5" />
            </button>

            <button
              onClick={handleRecognize}
              disabled={!hasDrawn}
              className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white font-semibold shadow-lg shadow-cyan-600/20 disabled:opacity-40 transition-all cursor-pointer"
            >
              <ScanText className="w-3.5 h-3.5" />
              <span>Recognize Handwriting</span>
            </button>
          </div>
        </div>

        {/* Quick Indic Handwriting Presets */}
        <div className="flex flex-wrap items-center gap-1.5 pt-2 text-[11px] border-t border-slate-800/50">
          <span className="text-slate-400 font-medium mr-1 flex items-center gap-1">
            <Type className="w-3 h-3 text-cyan-400" />
            <span>Stamp Indic Handwriting Samples:</span>
          </span>

          {[
            { text: 'నమస్కారం', label: 'Telugu: నమస్కారం' },
            { text: 'హైదరాబాద్ 50 కి.మీ', label: 'Telugu: హైదరాబాద్ 50 కి.మీ' },
            { text: 'नमस्ते भारत', label: 'Hindi: नमस्ते भारत' },
            { text: 'வணக்கம் தமிழ்நாடு', label: 'Tamil: வணக்கம்' },
            { text: 'ನಮಸ್ಕಾರ ಕರ್ನಾಟಕ', label: 'Kannada: ನಮಸ್ಕಾರ' },
            { text: 'നമസ്കാരം കേരളം', label: 'Malayalam: നമസ്കാരം' },
          ].map((sample) => (
            <button
              key={sample.label}
              onClick={() => handleStampSample(sample.text, sample.label)}
              className="px-2.5 py-1 rounded bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-800 hover:border-cyan-700/60 font-indic transition-all cursor-pointer"
            >
              {sample.text}
            </button>
          ))}
        </div>
      </div>
    </div>
  );

  if (isModal) {
    return (
      <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          className="w-full max-w-3xl"
        >
          {containerContent}
        </motion.div>
      </div>
    );
  }

  return containerContent;
};
