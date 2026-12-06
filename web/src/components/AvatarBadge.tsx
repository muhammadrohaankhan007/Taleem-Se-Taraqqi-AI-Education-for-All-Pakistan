import React from 'react';
import { AVATAR_OPTIONS } from './avatarOptions';

interface AvatarBadgeProps {
  avatarId?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

const SIZE_MAP = {
  sm: 'w-9 h-9',
  md: 'w-12 h-12',
  lg: 'w-14 h-14',
};

const VALID_IDS = new Set<string>(AVATAR_OPTIONS.map((a) => a.id));

export const AvatarBadge: React.FC<AvatarBadgeProps> = ({
  avatarId,
  size = 'md',
  className = '',
}) => {
  const dim = SIZE_MAP[size];

  if (!avatarId || !VALID_IDS.has(avatarId)) {
    const fallbackChar = (avatarId || 'A').slice(0, 1).toUpperCase();
    return (
      <span
        aria-hidden="true"
        className={`${dim} rounded-full bg-brand-100 border border-brand-200 text-brand-800 type-small font-semibold inline-flex items-center justify-center shrink-0 ${className}`}
      >
        {fallbackChar}
      </span>
    );
  }

  return (
    <span
      aria-hidden="true"
      className={`${dim} rounded-full overflow-hidden inline-flex items-center justify-center shrink-0 border border-border ${className}`}
    >
      {avatarId === 'student-girl' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#E6F4F1" />
          <path d="M12 64c2-15 10-22 20-22s18 7 20 22" fill="#115E59" />
          <path d="M18 30c0-10 6-17 14-17s14 7 14 17v12c0 4-3 7-7 7H25c-4 0-7-3-7-7V30z" fill="#0F766E" />
          <circle cx="32" cy="30" r="10.5" fill="#F1C7A5" />
          <circle cx="28.5" cy="29.5" r="1.4" fill="#1C1917" />
          <circle cx="35.5" cy="29.5" r="1.4" fill="#1C1917" />
          <path d="M29 34c1.6 1.6 4.4 1.6 6 0" stroke="#78350F" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
      )}

      {avatarId === 'student-boy' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#EDF7F5" />
          <path d="M12 64c2-15 10-21 20-21s18 6 20 21" fill="#134E4A" />
          <circle cx="32" cy="30" r="11" fill="#E8B892" />
          <path d="M21 26c1-8 5-13 11-13s10 5 11 13c-3-3-7-4-11-4s-8 1-11 4z" fill="#292524" />
          <circle cx="28.5" cy="30" r="1.4" fill="#1C1917" />
          <circle cx="35.5" cy="30" r="1.4" fill="#1C1917" />
          <path d="M29 35c1.6 1.5 4.4 1.5 6 0" stroke="#78350F" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
      )}

      {avatarId === 'woman-learner' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#FFF7ED" />
          <path d="M10 64c3-16 11-22 22-22s19 6 22 22" fill="#9A3412" />
          <path d="M17 31c0-11 6-18 15-18s15 7 15 18v15H17V31z" fill="#B45309" />
          <circle cx="32" cy="30" r="10.5" fill="#EAC09D" />
          <circle cx="28.5" cy="29.5" r="1.4" fill="#1C1917" />
          <circle cx="35.5" cy="29.5" r="1.4" fill="#1C1917" />
          <path d="M29 34.5c1.7 1.4 4.3 1.4 6 0" stroke="#78350F" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
      )}

      {avatarId === 'farmer' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#FEF9EC" />
          <path d="M11 64c2-15 10-21 21-21s19 6 21 21" fill="#14532D" />
          <circle cx="32" cy="32" r="10.5" fill="#DFAA82" />
          {/* Traditional cap with geometric trim */}
          <path d="M21 25c0-6 5-10 11-10s11 4 11 10H21z" fill="#115E59" />
          <path d="M21 24h22v2.5H21z" fill="#FCD34D" />
          <circle cx="28.5" cy="31.5" r="1.4" fill="#1C1917" />
          <circle cx="35.5" cy="31.5" r="1.4" fill="#1C1917" />
          <path d="M28.5 36.5c2 1.2 5 1.2 7 0" stroke="#57534E" strokeWidth="1.8" strokeLinecap="round" />
        </svg>
      )}

      {avatarId === 'artisan' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#F3EFE8" />
          <path d="M11 64c2-15 10-21 21-21s19 6 21 21" fill="#0F766E" />
          <path d="M26 43l6 7 6-7" stroke="#FAF8F4" strokeWidth="2.5" strokeLinejoin="round" />
          <circle cx="32" cy="30" r="10.5" fill="#E8B892" />
          <path d="M21.5 27c1-8 5-12 10.5-12s9.5 4 10.5 12c-3-2-6.5-3-10.5-3s-7.5 1-10.5 3z" fill="#1C1917" />
          <circle cx="28.5" cy="30" r="1.4" fill="#1C1917" />
          <circle cx="35.5" cy="30" r="1.4" fill="#1C1917" />
          <path d="M29 34.8c1.6 1.3 4.4 1.3 6 0" stroke="#78350F" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
      )}

      {avatarId === 'elder' && (
        <svg viewBox="0 0 64 64" className="w-full h-full" fill="none">
          <rect width="64" height="64" fill="#E6F4F1" />
          <path d="M11 64c2-15 10-21 21-21s19 6 21 21" fill="#57534E" />
          <circle cx="32" cy="30" r="10.5" fill="#E5B792" />
          <path d="M21.5 25c1-7 5-11 10.5-11s9.5 4 10.5 11c-3-2-6.5-2.5-10.5-2.5S24.5 23 21.5 25z" fill="#D6D3D1" />
          <circle cx="28" cy="30" r="3" stroke="#1C1917" strokeWidth="1.4" />
          <circle cx="36" cy="30" r="3" stroke="#1C1917" strokeWidth="1.4" />
          <path d="M31 30h2" stroke="#1C1917" strokeWidth="1.4" />
          <path d="M29 35.5c1.7 1.2 4.3 1.2 6 0" stroke="#57534E" strokeWidth="1.6" strokeLinecap="round" />
        </svg>
      )}
    </span>
  );
};
