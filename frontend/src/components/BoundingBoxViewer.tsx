import React, { useState, useRef } from 'react';
import type { OCRBoundingBox } from '../types';

interface BoundingBoxViewerProps {
  imageUrl: string | null;
  boxes: OCRBoundingBox[];
  selectedBoxId: string | null;
  onSelectBox: (boxId: string | null) => void;
}

export const BoundingBoxViewer: React.FC<BoundingBoxViewerProps> = ({
  imageUrl,
  boxes,
  selectedBoxId,
  onSelectBox,
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const [naturalDim, setNaturalDim] = useState<{ width: number; height: number }>({ width: 1, height: 1 });

  if (!imageUrl) {
    return (
      <div className="w-full h-80 rounded-xl border border-dashed border-slate-800 flex items-center justify-center bg-slate-950/40 text-slate-500 text-sm">
        No document image loaded
      </div>
    );
  }

  const handleImageLoad = (e: React.SyntheticEvent<HTMLImageElement>) => {
    const img = e.currentTarget;
    setNaturalDim({ width: img.naturalWidth || 1, height: img.naturalHeight || 1 });
  };

  return (
    <div 
      ref={containerRef} 
      className="relative w-full max-h-[520px] overflow-auto rounded-xl border border-slate-800 bg-slate-950/80 flex items-center justify-center p-3 select-none"
    >
      <div className="relative inline-block max-w-full">
        <img
          src={imageUrl}
          alt="Document preview"
          onLoad={handleImageLoad}
          className="max-h-[480px] w-auto object-contain rounded-lg block shadow-2xl"
        />

        {/* Overlay Bounding Boxes */}
        {boxes.map((box) => {
          const isSelected = selectedBoxId === box.id;
          const [rawYmin, rawXmin, rawYmax, rawXmax] = box.box;

          const y1 = Math.min(rawYmin, rawYmax);
          const y2 = Math.max(rawYmin, rawYmax);
          const x1 = Math.min(rawXmin, rawXmax);
          const x2 = Math.max(rawXmin, rawXmax);

          // Check if coords are normalized (0..1) or pixel coordinates
          const isNormalized = y2 <= 1.05 && x2 <= 1.05;
          const topPercent = isNormalized
            ? Math.max(0, Math.min(100, y1 * 100))
            : Math.max(0, Math.min(100, (y1 / Math.max(1, naturalDim.height)) * 100));
          const leftPercent = isNormalized
            ? Math.max(0, Math.min(100, x1 * 100))
            : Math.max(0, Math.min(100, (x1 / Math.max(1, naturalDim.width)) * 100));
          const widthPercent = isNormalized
            ? Math.max(0.5, Math.min(100 - leftPercent, (x2 - x1) * 100))
            : Math.max(0.5, Math.min(100 - leftPercent, ((x2 - x1) / Math.max(1, naturalDim.width)) * 100));
          const heightPercent = isNormalized
            ? Math.max(0.5, Math.min(100 - topPercent, (y2 - y1) * 100))
            : Math.max(0.5, Math.min(100 - topPercent, ((y2 - y1) / Math.max(1, naturalDim.height)) * 100));

          return (
            <div
              key={box.id}
              onClick={(e) => {
                e.stopPropagation();
                onSelectBox(isSelected ? null : box.id);
              }}
              style={{
                top: `${topPercent}%`,
                left: `${leftPercent}%`,
                width: `${widthPercent}%`,
                height: `${heightPercent}%`,
              }}
              title={`${box.text || 'Text region'} (${Math.round((box.confidence || 0.9) * 100)}%)`}
              className={`absolute cursor-pointer border-2 rounded-sm transition-all group ${
                isSelected
                  ? 'border-emerald-400 bg-emerald-500/30 ring-2 ring-emerald-400/60 z-20 shadow-[0_0_12px_rgba(52,211,153,0.5)]'
                  : 'border-cyan-400/80 bg-cyan-500/15 hover:border-amber-400 hover:bg-amber-500/25 z-10 shadow-[0_0_6px_rgba(6,182,212,0.3)]'
              }`}
            >
              <span className={`absolute -top-6 left-0 px-1.5 py-0.5 bg-slate-900/95 text-[11px] font-sans font-medium text-cyan-200 rounded border border-cyan-500/50 whitespace-nowrap pointer-events-none shadow-lg z-30 transition-opacity ${
                isSelected ? 'opacity-100 ring-1 ring-cyan-400' : 'opacity-0 group-hover:opacity-100'
              }`}>
                {box.text ? box.text.slice(0, 30) : box.id} • {Math.round((box.confidence || 0.9) * 100)}%
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
