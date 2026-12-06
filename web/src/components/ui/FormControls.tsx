import React from 'react';
import { Search, Check } from 'lucide-react';

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
  helperText?: string;
  errorText?: string;
}

export const Input: React.FC<InputProps> = ({
  id,
  label,
  helperText,
  errorText,
  className = '',
  ...rest
}) => {
  const inputId = id ?? `input-${label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
  return (
    <div className="space-y-1.5">
      <label htmlFor={inputId} className="block type-small font-semibold text-ink">
        {label}
      </label>
      <input
        id={inputId}
        className={`w-full min-h-[48px] px-3.5 py-2.5 rounded-control bg-surface-raised border border-border-strong text-ink type-body placeholder:text-ink-muted transition-colors duration-150 ${className}`}
        {...rest}
      />
      {errorText ? (
        <p className="type-caption text-danger-ink font-medium">{errorText}</p>
      ) : helperText ? (
        <p className="type-caption text-ink-muted">{helperText}</p>
      ) : null}
    </div>
  );
};

export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  helperText?: string;
}

export const Select: React.FC<SelectProps> = ({
  id,
  label,
  helperText,
  className = '',
  children,
  ...rest
}) => {
  const selectId = id ?? `select-${label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
  return (
    <div className="space-y-1.5">
      <label htmlFor={selectId} className="block type-small font-semibold text-ink">
        {label}
      </label>
      <select
        id={selectId}
        className={`w-full min-h-[48px] px-3.5 py-2.5 rounded-control bg-surface-raised border border-border-strong text-ink type-body transition-colors duration-150 ${className}`}
        {...rest}
      >
        {children}
      </select>
      {helperText && <p className="type-caption text-ink-muted">{helperText}</p>}
    </div>
  );
};

export interface SearchFieldProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
  hideLabel?: boolean;
}

export const SearchField: React.FC<SearchFieldProps> = ({
  id,
  label,
  hideLabel = false,
  className = '',
  ...rest
}) => {
  const inputId = id ?? `search-${label.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`;
  return (
    <div className="space-y-1.5">
      <label
        htmlFor={inputId}
        className={hideLabel ? 'sr-only' : 'block type-small font-semibold text-ink'}
      >
        {label}
      </label>
      <div className="relative">
        <Search
          strokeWidth={1.75}
          className="w-5 h-5 text-ink-muted absolute start-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
        />
        <input
          id={inputId}
          type="search"
          className={`w-full min-h-[48px] ps-11 pe-3.5 py-2.5 rounded-control bg-surface-raised border border-border-strong text-ink type-body placeholder:text-ink-muted transition-colors duration-150 ${className}`}
          {...rest}
        />
      </div>
    </div>
  );
};

export interface ChoiceRowProps {
  label: string;
  description?: string;
  selected: boolean;
  mode?: 'checkbox' | 'radio';
  onToggle: () => void;
  testId?: string;
}

export const ChoiceRow: React.FC<ChoiceRowProps> = ({
  label,
  description,
  selected,
  mode = 'checkbox',
  onToggle,
  testId,
}) => (
  <button
    type="button"
    role={mode}
    aria-checked={selected}
    data-testid={testId}
    onClick={onToggle}
    className={`w-full min-h-[48px] px-4 py-3 rounded-control border text-start flex items-center justify-between gap-3 transition-colors duration-150 cursor-pointer ${
      selected
        ? 'bg-brand-100 border-brand-700 text-ink'
        : 'bg-surface-raised border-border hover:border-border-strong text-ink'
    }`}
  >
    <span className="space-y-0.5">
      <span className="block type-small font-semibold text-ink">{label}</span>
      {description && <span className="block type-caption text-ink-muted">{description}</span>}
    </span>
    <span
      aria-hidden="true"
      className={`w-5 h-5 shrink-0 flex items-center justify-center border ${
        mode === 'radio' ? 'rounded-full' : 'rounded'
      } ${
        selected
          ? 'bg-brand-700 border-brand-700 text-ink-inverse'
          : 'bg-surface-raised border-border-strong'
      }`}
    >
      {selected && <Check strokeWidth={2.25} className="w-3.5 h-3.5" />}
    </span>
  </button>
);
