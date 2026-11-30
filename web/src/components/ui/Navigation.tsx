import React from 'react';
import { Check, X } from 'lucide-react';

export interface TabItem {
  id: string;
  label: string;
  testId?: string;
}

export interface TabsProps {
  items: TabItem[];
  activeId: string;
  onChange: (id: string) => void;
  ariaLabel: string;
}

export const Tabs: React.FC<TabsProps> = ({ items, activeId, onChange, ariaLabel }) => (
  <div role="tablist" aria-label={ariaLabel} className="flex flex-wrap gap-2">
    {items.map((item) => {
      const active = item.id === activeId;
      return (
        <button
          key={item.id}
          type="button"
          role="tab"
          aria-selected={active}
          data-testid={item.testId}
          onClick={() => onChange(item.id)}
          className={`min-h-[44px] px-4 py-2 rounded-control border type-small font-semibold transition-colors duration-150 cursor-pointer ${
            active
              ? 'bg-brand-700 border-brand-700 text-ink-inverse'
              : 'bg-surface-raised border-border text-ink hover:border-border-strong'
          }`}
        >
          {item.label}
        </button>
      );
    })}
  </div>
);

export interface StepItem {
  id: string;
  label: string;
}

export interface StepperProps {
  steps: StepItem[];
  currentIndex: number;
}

export const Stepper: React.FC<StepperProps> = ({ steps, currentIndex }) => (
  <ol className="flex items-center gap-2 sm:gap-3" aria-label="Progress">
    {steps.map((step, idx) => {
      const done = idx < currentIndex;
      const active = idx === currentIndex;
      return (
        <li key={step.id} className="flex items-center gap-2 flex-1 min-w-0">
          <span
            aria-current={active ? 'step' : undefined}
            className={`w-7 h-7 shrink-0 rounded-full flex items-center justify-center type-caption font-semibold border ${
              done
                ? 'bg-brand-700 border-brand-700 text-ink-inverse'
                : active
                ? 'bg-brand-100 border-brand-700 text-brand-800'
                : 'bg-surface-raised border-border-strong text-ink-muted'
            }`}
          >
            {done ? <Check strokeWidth={2.25} className="w-4 h-4" /> : idx + 1}
          </span>
          <span
            className={`type-caption truncate ${
              active ? 'font-semibold text-ink' : 'text-ink-muted'
            }`}
          >
            {step.label}
          </span>
        </li>
      );
    })}
  </ol>
);

export interface ListRowProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  title: string;
  subtitle?: string;
  meta?: React.ReactNode;
  selected?: boolean;
  leadingIcon?: React.ReactNode;
  testId?: string;
}

export const ListRow: React.FC<ListRowProps> = ({
  title,
  subtitle,
  meta,
  selected = false,
  leadingIcon,
  testId,
  className = '',
  type = 'button',
  ...rest
}) => (
  <button
    type={type}
    data-testid={testId}
    className={`w-full min-h-[48px] px-4 py-3 text-start flex items-center justify-between gap-3 border-b last:border-b-0 border-border transition-colors duration-150 cursor-pointer ${
      selected
        ? 'bg-brand-100 text-ink font-semibold'
        : 'bg-surface-raised hover:bg-surface-subtle text-ink'
    } ${className}`}
    {...rest}
  >
    <span className="flex items-center gap-3 min-w-0">
      {leadingIcon && <span className="shrink-0 text-brand-600">{leadingIcon}</span>}
      <span className="min-w-0">
        <span className="block type-small font-semibold text-ink truncate">{title}</span>
        {subtitle && <span className="block type-caption text-ink-muted truncate">{subtitle}</span>}
      </span>
    </span>
    <span className="flex items-center gap-2 shrink-0">
      {meta}
      {selected && <Check strokeWidth={2.25} className="w-4 h-4 text-brand-700" />}
    </span>
  </button>
);

export interface ModalProps {
  open: boolean;
  title: string;
  closeLabel: string;
  onClose: () => void;
  children: React.ReactNode;
}

export const Modal: React.FC<ModalProps> = ({ open, title, closeLabel, onClose, children }) => {
  if (!open) return null;
  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="ui-modal-title"
      className="fixed inset-0 z-50 bg-ink/40 flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg max-h-[85vh] overflow-y-auto bg-surface-raised border border-border rounded-card p-6 space-y-4 shadow-overlay"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <h2 id="ui-modal-title" className="type-h3 text-ink">
            {title}
          </h2>
          <button
            type="button"
            aria-label={closeLabel}
            onClick={onClose}
            className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-control border border-border hover:bg-surface-subtle text-ink cursor-pointer"
          >
            <X strokeWidth={1.75} className="w-5 h-5" />
          </button>
        </div>
        <div>{children}</div>
      </div>
    </div>
  );
};
