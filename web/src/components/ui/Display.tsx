import React from 'react';
import { Info, AlertTriangle, FileEdit, ShieldAlert, CheckCircle2 } from 'lucide-react';

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  padding?: 'default' | 'compact' | 'none';
}

export const Card: React.FC<CardProps> = ({
  padding = 'default',
  className = '',
  children,
  ...rest
}) => {
  const padClass =
    padding === 'none' ? '' : padding === 'compact' ? 'p-4' : 'p-5 sm:p-6';
  return (
    <div
      className={`bg-surface-raised border border-border rounded-card ${padClass} ${className}`}
      {...rest}
    >
      {children}
    </div>
  );
};

export type NoticeTone = 'info' | 'warning' | 'draft' | 'danger' | 'success';

export interface NoticeProps {
  tone?: NoticeTone;
  title?: string;
  children: React.ReactNode;
  testId?: string;
  className?: string;
}

const NOTICE_STYLES: Record<NoticeTone, string> = {
  info: 'bg-info-bg border-info-border text-info-ink',
  warning: 'bg-warning-bg border-warning-border text-warning-ink',
  draft: 'bg-surface-subtle border-border text-ink',
  danger: 'bg-danger-bg border-danger-border text-danger-ink',
  success: 'bg-success-bg border-success-border text-success-ink',
};

const NOTICE_ICON: Record<NoticeTone, React.ReactNode> = {
  info: <Info strokeWidth={1.75} className="w-5 h-5 shrink-0 mt-0.5" />,
  warning: <AlertTriangle strokeWidth={1.75} className="w-5 h-5 shrink-0 mt-0.5" />,
  draft: <FileEdit strokeWidth={1.75} className="w-5 h-5 shrink-0 mt-0.5 text-ink-muted" />,
  danger: <ShieldAlert strokeWidth={1.75} className="w-5 h-5 shrink-0 mt-0.5" />,
  success: <CheckCircle2 strokeWidth={1.75} className="w-5 h-5 shrink-0 mt-0.5" />,
};

export const Notice: React.FC<NoticeProps> = ({
  tone = 'info',
  title,
  children,
  testId,
  className = '',
}) => (
  <div
    data-testid={testId}
    className={`rounded-card border p-4 flex items-start gap-3 type-small ${NOTICE_STYLES[tone]} ${className}`}
  >
    <span aria-hidden="true">{NOTICE_ICON[tone]}</span>
    <div className="space-y-1 min-w-0 flex-1">
      {title && <p className="font-semibold">{title}</p>}
      <div>{children}</div>
    </div>
  </div>
);

export type ChipTone = 'neutral' | 'brand' | 'success' | 'warning';

export interface ChipProps {
  tone?: ChipTone;
  children: React.ReactNode;
  className?: string;
}

const CHIP_STYLES: Record<ChipTone, string> = {
  neutral: 'bg-surface-subtle border-border text-ink',
  brand: 'bg-brand-100 border-brand-200 text-brand-800',
  success: 'bg-success-bg border-success-border text-success-ink',
  warning: 'bg-warning-bg border-warning-border text-warning-ink',
};

export const Chip: React.FC<ChipProps> = ({ tone = 'neutral', children, className = '' }) => (
  <span
    className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-control border type-caption font-semibold ${CHIP_STYLES[tone]} ${className}`}
  >
    {children}
  </span>
);

export interface StatProps {
  label: string;
  value: string | number;
  unit?: string;
  source?: string;
  testId?: string;
}

export const Stat: React.FC<StatProps> = ({ label, value, unit, source, testId }) => (
  <div
    data-testid={testId}
    className="p-4 rounded-card bg-surface-subtle border border-border space-y-1"
  >
    <span className="block type-caption font-medium text-ink-muted">{label}</span>
    <div className="flex items-baseline gap-1.5">
      <span className="type-h3 font-semibold text-ink tabular-nums">{value}</span>
      {unit && <span className="type-small text-ink-muted">{unit}</span>}
    </div>
    {source && <span className="block type-caption text-ink-muted">{source}</span>}
  </div>
);

export interface ProgressBarProps {
  value: number;
  max?: number;
  label: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ value, max = 100, label }) => {
  const pct = Math.max(0, Math.min(100, Math.round((value / max) * 100)));
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuenow={pct}
      aria-valuemin={0}
      aria-valuemax={100}
      className="w-full h-2 rounded-full bg-surface-subtle border border-border overflow-hidden"
    >
      <div
        className="h-full bg-brand-700 transition-all duration-200"
        style={{ width: `${pct}%` }}
      />
    </div>
  );
};
