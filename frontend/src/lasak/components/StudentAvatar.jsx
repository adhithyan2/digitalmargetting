import React, { useId, useState } from 'react';
import { getStoredUser } from '../services/lasakApi';

// Original 3D-style student avatar (owner request): layered gradients,
// highlights and soft shadow give depth — not a flat icon/doll.
// Customisable per student: style, hair, outfit, skin, cap, glasses,
// backpack. Saved in localStorage keyed by student id.
export const AVATAR_DEFAULT = {
  style: 'short', hair: '#3B2F2F', outfit: '#4F46E5',
  skin: '#FFD9B3', cap: true, glasses: false, backpack: true,
};

export function loadAvatarConfig() {
  try {
    const id = getStoredUser()?.id || 'guest';
    const raw = localStorage.getItem(`lasak-avatar-${id}`);
    return { ...AVATAR_DEFAULT, ...(raw ? JSON.parse(raw) : {}) };
  } catch { return { ...AVATAR_DEFAULT }; }
}

export function saveAvatarConfig(cfg) {
  try {
    const id = getStoredUser()?.id || 'guest';
    localStorage.setItem(`lasak-avatar-${id}`, JSON.stringify(cfg));
  } catch { /* private mode */ }
}

function shade(hex, amt) {
  const n = parseInt(hex.slice(1), 16);
  const f = (v) => Math.max(0, Math.min(255, v + amt));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}

export default function StudentAvatar({ config, size = 72 }) {
  const cfg = { ...AVATAR_DEFAULT, ...(config || loadAvatarConfig()) };
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const longHair = cfg.style === 'long';
  return (
    <svg width={size} height={size * 1.12} viewBox="0 0 100 112"
      role="img" aria-label="Your 3D student avatar"
      style={{ filter: 'drop-shadow(0 10px 12px rgba(15,23,42,0.30))' }}>
      <defs>
        <radialGradient id={`skin${uid}`} cx="38%" cy="30%" r="80%">
          <stop offset="0%" stopColor={shade(cfg.skin, 28)} />
          <stop offset="70%" stopColor={cfg.skin} />
          <stop offset="100%" stopColor={shade(cfg.skin, -32)} />
        </radialGradient>
        <linearGradient id={`outfit${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={shade(cfg.outfit, 42)} />
          <stop offset="100%" stopColor={shade(cfg.outfit, -38)} />
        </linearGradient>
        <linearGradient id={`hair${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={shade(cfg.hair, 46)} />
          <stop offset="100%" stopColor={shade(cfg.hair, -18)} />
        </linearGradient>
        <radialGradient id={`pack${uid}`} cx="35%" cy="25%" r="90%">
          <stop offset="0%" stopColor="#FBBF24" />
          <stop offset="100%" stopColor="#D97706" />
        </radialGradient>
      </defs>
      <ellipse cx="50" cy="106" rx="26" ry="5" fill="#0F172A" opacity="0.18" />
      {cfg.backpack && (
        <>
          <rect x="8" y="56" width="20" height="38" rx="10" fill={`url(#pack${uid})`} />
          <rect x="72" y="56" width="20" height="38" rx="10" fill={`url(#pack${uid})`} />
          <rect x="12" y="66" width="12" height="16" rx="5" fill="#B45309" opacity="0.55" />
          <rect x="76" y="66" width="12" height="16" rx="5" fill="#B45309" opacity="0.55" />
        </>
      )}
      {longHair && (
        <path d="M24 34c0-16 12-26 26-26s26 10 26 26v34c0 6-8 8-11 3V40H35v31c-3 5-11 3-11-3z"
          fill={`url(#hair${uid})`} />
      )}
      {/* legs + shoes */}
      <rect x="38" y="92" width="9" height="12" rx="4" fill="#334155" />
      <rect x="53" y="92" width="9" height="12" rx="4" fill="#1E293B" />
      <ellipse cx="41" cy="105" rx="8" ry="4" fill="#FFFFFF" />
      <ellipse cx="59" cy="105" rx="8" ry="4" fill="#E2E8F0" />
      {/* body */}
      <path d="M28 98c0-22 9-36 22-36s22 14 22 36z" fill={`url(#outfit${uid})`} />
      <ellipse cx="40" cy="74" rx="7" ry="14" fill="#FFFFFF" opacity="0.16" />
      <path d="M41 66h18l-9 12z" fill="#EEF2FF" />
      {/* arms */}
      <path d="M29 70c-7 4-10 12-8 20 1 4 7 4 9 0l5-14z" fill={shade(cfg.outfit, -22)} />
      <path d="M71 70c7 4 10 12 8 20-1 4-7 4-9 0l-5-14z" fill={shade(cfg.outfit, -30)} />
      <circle cx="24" cy="91" r="5" fill={cfg.skin} />
      <circle cx="76" cy="91" r="5" fill={shade(cfg.skin, -14)} />
      {/* book */}
      <rect x="39" y="82" width="22" height="16" rx="3" fill="#FFFFFF" />
      <line x1="50" y1="82" x2="50" y2="98" stroke="#CBD5E1" strokeWidth="2.5" />
      {/* head */}
      <rect x="44" y="52" width="12" height="12" rx="5" fill={shade(cfg.skin, -18)} />
      <circle cx="50" cy="38" r="25" fill={`url(#skin${uid})`} />
      <ellipse cx="41" cy="27" rx="9" ry="6" fill="#FFFFFF" opacity="0.35" />
      {!longHair && (
        <path d="M25 37c0-15 11-24 25-24s25 9 25 24c0 3-2 4-5 2-4-8-11-11-20-11s-16 3-20 11c-3 2-5 1-5-2z"
          fill={`url(#hair${uid})`} />
      )}
      {longHair && (
        <path d="M25 36c1-14 12-22 25-22s24 8 25 22c-6-8-14-11-25-11s-19 3-25 11z"
          fill={`url(#hair${uid})`} />
      )}
      {cfg.cap && (
        <>
          <path d="M50 2l32 13-32 13L18 15z" fill="#0F172A" />
          <path d="M34 21v10c0 5 32 5 32 0V21L50 28z" fill="#1E293B" />
          <line x1="80" y1="16" x2="80" y2="34" stroke="#F59E0B" strokeWidth="4" strokeLinecap="round" />
          <circle cx="80" cy="37" r="4.5" fill="#F59E0B" />
        </>
      )}
      <circle cx="41" cy="40" r="3.2" fill="#0F172A" />
      <circle cx="59" cy="40" r="3.2" fill="#0F172A" />
      <circle cx="42.2" cy="38.8" r="1.1" fill="#FFFFFF" />
      <circle cx="60.2" cy="38.8" r="1.1" fill="#FFFFFF" />
      {cfg.glasses && (
        <g fill="none" stroke="#0F172A" strokeWidth="2.6">
          <circle cx="41" cy="40" r="8.5" />
          <circle cx="59" cy="40" r="8.5" />
          <line x1="49.5" y1="40" x2="50.5" y2="40" />
        </g>
      )}
      <path d="M43 49c3 3.4 11 3.4 14 0" fill="none" stroke="#0F172A"
        strokeWidth="3" strokeLinecap="round" />
      <circle cx="33" cy="47" r="4.5" fill="#FDA4AF" opacity="0.7" />
      <circle cx="67" cy="47" r="4.5" fill="#FDA4AF" opacity="0.7" />
    </svg>
  );
}

const SWATCHES = {
  hair: ['#3B2F2F', '#111827', '#7C4A21', '#B45309', '#4F46E5', '#DB2777'],
  outfit: ['#4F46E5', '#0EA5E9', '#16A34A', '#F59E0B', '#DB2777', '#0F172A'],
  skin: ['#FFE0C2', '#FFD9B3', '#F2C297', '#D99A63', '#A96B3F'],
};

export function AvatarEditor() {
  const [cfg, setCfg] = useState(loadAvatarConfig);
  const [saved, setSaved] = useState(false);
  const update = (patch) => {
    const next = { ...cfg, ...patch };
    setCfg(next); saveAvatarConfig(next); setSaved(true);
  };
  const swatches = (key, label) => (
    <div>
      <p className="tw-text-sm tw-font-semibold tw-mb-1.5">{label}</p>
      <div className="tw-flex tw-gap-2" role="radiogroup" aria-label={label}>
        {SWATCHES[key].map((c) => (
          <button key={c} type="button" role="radio"
            aria-checked={cfg[key] === c} aria-label={`${label} ${c}`}
            onClick={() => update({ [key]: c })}
            className="tw-w-9 tw-h-9 tw-rounded-full tw-border-2 tw-border-solid"
            style={{
              background: c,
              borderColor: cfg[key] === c ? '#4F46E5' : '#E2E8F0',
              boxShadow: cfg[key] === c
                ? '0 0 0 3px rgba(79,70,229,0.25)' : 'none',
            }} />
        ))}
      </div>
    </div>
  );
  const toggle = (key, label) => (
    <button type="button" aria-pressed={cfg[key]}
      onClick={() => update({ [key]: !cfg[key] })}
      className={`tw-rounded-full tw-px-4 tw-py-2 tw-font-semibold tw-text-sm ${cfg[key]
        ? 'tw-bg-primary tw-text-white' : 'tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant'}`}>
      {label} {cfg[key] ? '✓' : ''}
    </button>
  );
  return (
    <section aria-label="Edit your avatar"
      className="tw-rounded-2xl tw-border tw-border-solid tw-border-outlineVariant tw-bg-surface tw-p-5">
      <h2 className="tw-font-display tw-text-xl tw-font-bold">
        Edit your 3D avatar
      </h2>
      <p className="tw-text-sm tw-text-muted tw-mb-4">
        This avatar travels on your world map. Changes save automatically.
      </p>
      <div className="tw-flex tw-flex-wrap tw-gap-6">
        <div className="tw-grid tw-place-items-center tw-rounded-2xl tw-bg-[#EEF2FF] tw-px-8 tw-py-4">
          <span className="auto-avatar-bob tw-block">
            <StudentAvatar config={cfg} size={110} />
          </span>
          {saved && (
            <span role="status" className="tw-text-xs tw-font-semibold tw-text-success">
              Saved ✓
            </span>
          )}
        </div>
        <div className="tw-grid tw-gap-4 tw-flex-1 tw-min-w-[240px]">
          <div>
            <p className="tw-text-sm tw-font-semibold tw-mb-1.5">Character style</p>
            <div className="tw-flex tw-gap-2">
              {[['short', 'Short hair'], ['long', 'Long hair']].map(([v, l]) => (
                <button key={v} type="button" aria-pressed={cfg.style === v}
                  onClick={() => update({ style: v })}
                  className={`tw-rounded-full tw-px-4 tw-py-2 tw-font-semibold tw-text-sm ${cfg.style === v
                    ? 'tw-bg-primary tw-text-white' : 'tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant'}`}>
                  {l}
                </button>
              ))}
            </div>
          </div>
          {swatches('hair', 'Hair colour')}
          {swatches('outfit', 'Outfit colour')}
          {swatches('skin', 'Skin tone')}
          <div className="tw-flex tw-flex-wrap tw-gap-2">
            {toggle('cap', 'Graduation cap')}
            {toggle('glasses', 'Glasses')}
            {toggle('backpack', 'Backpack')}
          </div>
        </div>
      </div>
    </section>
  );
}
