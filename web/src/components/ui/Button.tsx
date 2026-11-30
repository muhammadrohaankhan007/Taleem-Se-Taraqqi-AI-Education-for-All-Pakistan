import React from 'react';

export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger';
export type ButtonSize = 'md' | 'sm';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary:
    'bg-brand-700 hover:bg-brand-800 text-ink-inverse border border-brand-700 hover:border-brand-800',
  secondary:
    'bg-surface-raised hover:bg-surface-subtle text-ink border border-border-strong',
  ghost:
    'bg-transparent hover:bg-surface-subtle text-ink border border-transparent',
  danger:
    'bg-danger-solid hover:bg-danger-ink text-ink-inverse border border-danger-solid',
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  md: 'min-h-[48px] px-5 py-2.5 type-small font-semibold',
  sm: 'min-h-[44px] px-4 py-2 type-small font-semibold',
};

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  fullWidth = false,
  className = '',
  type = 'button',
  children,
  ...rest
}) => (
  <button
    type={type}
    className={`inline-flex items-center justify-center gap-2 rounded-control transition-colors duration-150 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer ${VARIANT_CLASSES[variant]} ${SIZE_CLASSES[size]} ${fullWidth ? 'w-full' : ''} ${className}`}
    {...rest}
  >
    {children}
  </button>
);

export interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  label: string;
  variant?: 'secondary' | 'ghost';
}

export const IconButton: React.FC<IconButtonProps> = ({
  label,
  variant = 'secondary',
  className = '',
  type = 'button',
  children,
  ...rest
}) => (
  <button
    type={type}
    aria-label={label}
    title={label}
    className={`inline-flex items-center justify-center min-h-[44px] min-w-[44px] p-2 rounded-control transition-colors duration-150 cursor-pointer ${
      variant === 'secondary'
        ? 'bg-surface-raised hover:bg-surface-subtle text-ink border border-border'
        : 'bg-transparent hover:bg-surface-subtle text-ink border border-transparent'
    } ${className}`}
    {...rest}
  >
    {children}
  </button>
);
