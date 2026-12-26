import React from 'react';

interface SkeletonProps {
  className?: string;
  variant?: 'text' | 'rect' | 'circle';
}

export const Skeleton: React.FC<SkeletonProps> = ({ className = '', variant = 'rect' }) => {
  const baseClasses = 'animate-pulse bg-slate-800/60 border border-slate-700/30';
  const roundedClass =
    variant === 'circle' ? 'rounded-full' : variant === 'text' ? 'rounded h-4 my-1' : 'rounded-lg';

  return <div className={`${baseClasses} ${roundedClass} ${className}`} />;
};
