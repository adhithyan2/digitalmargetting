/** LASAK EDU design tokens (Increment 12: neat, clean light LMS theme).
 * Prefix decision: 'tw-' — Bootstrap 5 is still loaded for legacy routes and
 * defines colliding utilities (.container, .flex helpers, .text-*, spacing).
 * Prefixing every Tailwind utility (tw-flex, lg:tw-grid, ...) makes collisions
 * impossible during coexistence, at the cost of slightly longer class names.
 * Preflight is disabled so Tailwind's reset cannot disturb legacy Bootstrap pages.
 *
 * Token NAMES are unchanged from the dark theme so every page inherits the
 * light palette without edits. Values are chosen for how tokens are actually
 * used across pages:
 * - canvas #F8FAFC page background; surface white cards; containerLow faint
 *   inset/input fill; container light-gray chip/hover fill; containerHigh
 *   progress tracks + icon tiles; containerHighest strongest gray fill.
 * - ink slate-900 headings/body; muted slate-500 secondary text.
 * - primary/primaryContainer both #2563EB: primary is used as text, border,
 *   progress fill and tint base (bg-primaryContainer/30); primaryContainer as
 *   solid button/tab background behind white text.
 * - secondary violet text/fill; secondaryContainer deep violet behind white
 *   badge text; tertiary teal text; tertiaryContainer pale teal used only as
 *   the border of simulated-data chips.
 * - gold amber-600 (readable as text on white, solid behind white text);
 *   success green-600; error red-600 — all readable on white/light tints.
 */
/** @type {import('tailwindcss').Config} */
export default {
  prefix: 'tw-',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  corePlugins: { preflight: false },
  theme: {
    extend: {
      colors: {
        canvas: '#F8FAFC',
        surface: '#FFFFFF',
        containerLow: '#F8FAFC',
        container: '#F1F5F9',
        containerHigh: '#E2E8F0',
        containerHighest: '#CBD5E1',
        ink: '#0F172A',
        muted: '#475569',
        outline: '#94A3B8',
        outlineVariant: '#E2E8F0',
        primary: '#4F46E5',
        primaryContainer: '#4F46E5',
        primarySoft: '#EEF2FF',
        reward: '#F59E0B',
        secondary: '#7C3AED',
        secondaryContainer: '#6D28D9',
        tertiary: '#0F766E',
        tertiaryContainer: '#99F6E4',
        gold: '#D97706',
        success: '#16A34A',
        error: '#DC2626',
      },
      fontFamily: {
        display: ['Inter', 'system-ui', 'sans-serif'],
        body: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"Source Code Pro"', 'ui-monospace', 'monospace'],
      },
      borderRadius: { lasakSm: '6px', lasak: '12px', lasakLg: '16px', lasakXl: '20px' },
      boxShadow: {
        glow: '0 0 0 3px rgba(79,70,229,.18), 0 8px 24px rgba(15,23,42,.08)',
        goldGlow: '0 0 0 3px rgba(217,119,6,.18), 0 8px 24px rgba(15,23,42,.08)',
        glass: '0 1px 2px rgba(15,23,42,.05), 0 8px 24px rgba(15,23,42,.06)',
      },
      transitionDuration: { state: '150ms', enter: '240ms', exit: '160ms' },
      transitionTimingFunction: { enter: 'cubic-bezier(0.2,0,0,1)' },
      keyframes: {
        lasakEnter: { from: { opacity: '0', transform: 'translateY(8px)' }, to: { opacity: '1', transform: 'none' } },
        lasakPulse: { '0%,100%': { boxShadow: '0 0 0 2px rgba(79,70,229,.25)' }, '50%': { boxShadow: '0 0 0 5px rgba(79,70,229,.12)' } },
      },
      animation: { lasakEnter: 'lasakEnter 240ms cubic-bezier(0.2,0,0,1) both', lasakPulse: 'lasakPulse 2.4s ease-in-out infinite' },
      maxWidth: { shell: '1440px' },
    },
  },
  plugins: [],
};
