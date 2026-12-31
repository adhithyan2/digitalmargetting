import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';

// v3 Phase 6 reusable guided tutorial engine.
// One instruction at a time, spotlight + tooltip on the element with
// data-tutorial-id === step.targetId. Advances ONLY when the parent's
// validate(step) reports the real action done. Hint after
// hintAfterFails failed attempts or hintAfterIdleSeconds idle.
// Skip/Replay are parent-controlled; status persistence is the
// parent's job (Phase 2 tutorial-progress API). Missing targets,
// resize/scroll, keyboard and screen readers never trap the student:
// the card stays reachable, Esc skips, aria-live announces steps.
export default function TutorialOverlay({
  steps, stepIndex, validate, onAdvance, onSkip,
  hintAfterFails = 2, hintAfterIdleSeconds = 20,
}) {
  const step = steps[stepIndex];
  const [rect, setRect] = useState(null);
  const [fails, setFails] = useState(0);
  const [idle, setIdle] = useState(false);
  const [message, setMessage] = useState('');
  const validateRef = useRef(validate);
  validateRef.current = validate;
  const advancedFor = useRef(-1);

  const locate = useCallback(() => {
    if (!step) return;
    const el = document.querySelector(
      `[data-tutorial-id="${step.targetId}"]`);
    if (!el) { setRect(null); return; }
    const r = el.getBoundingClientRect();
    setRect({ top: r.top, left: r.left, width: r.width, height: r.height });
  }, [step]);

  useEffect(() => {
    setFails(0); setIdle(false); setMessage('');
    advancedFor.current = -1;
    locate();
    const el = step && document.querySelector(
      `[data-tutorial-id="${step.targetId}"]`);
    if (el) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    const t = setTimeout(locate, 350);
    const idleTimer = setTimeout(
      () => setIdle(true), hintAfterIdleSeconds * 1000);
    window.addEventListener('resize', locate);
    window.addEventListener('scroll', locate, true);
    return () => {
      clearTimeout(t); clearTimeout(idleTimer);
      window.removeEventListener('resize', locate);
      window.removeEventListener('scroll', locate, true);
    };
  }, [stepIndex, locate, hintAfterIdleSeconds, step]);

  // Poll validation (state changes from typing/selecting) + count a
  // failed attempt only on deliberate events (click/change/blur).
  useEffect(() => {
    if (!step) return undefined;
    const check = (countFail) => {
      const result = validateRef.current(step) || {};
      if (result.ok) {
        if (advancedFor.current !== stepIndex) {
          advancedFor.current = stepIndex;
          onAdvance(stepIndex);
        }
      } else if (countFail && result.attempted) {
        setFails((f) => f + 1);
        if (result.message) setMessage(result.message);
      } else if (result.message) {
        setMessage(result.message);
      }
    };
    const poll = setInterval(() => check(false), 400);
    const onEvent = () => setTimeout(() => check(true), 50);
    document.addEventListener('click', onEvent, true);
    document.addEventListener('change', onEvent, true);
    document.addEventListener('focusout', onEvent, true);
    const onKey = (e) => { if (e.key === 'Escape') onSkip(); };
    document.addEventListener('keydown', onKey);
    return () => {
      clearInterval(poll);
      document.removeEventListener('click', onEvent, true);
      document.removeEventListener('change', onEvent, true);
      document.removeEventListener('focusout', onEvent, true);
      document.removeEventListener('keydown', onKey);
    };
  }, [step, stepIndex, onAdvance, onSkip]);

  if (!step) return null;
  const showHint = fails >= hintAfterFails || idle;
  return createPortal(
    <div className="tw-fixed tw-inset-0 tw-z-50 tw-pointer-events-none"
      role="dialog" aria-label={`Tutorial step ${stepIndex + 1} of ${steps.length}`}>
      {rect && (
        <div aria-hidden="true" style={{
          position: 'fixed', top: rect.top - 6, left: rect.left - 6,
          width: rect.width + 12, height: rect.height + 12,
          border: '3px solid #4F46E5', borderRadius: 12,
          boxShadow: '0 0 0 9999px rgba(15,23,42,0.45)',
          transition: 'all 200ms ease',
        }} />
      )}
      <div className="tw-pointer-events-auto tw-bg-surface tw-border tw-border-solid tw-border-outlineVariant tw-rounded-2xl tw-shadow-xl tw-p-4"
        style={{ position: 'fixed', bottom: 96, left: '50%',
          transform: 'translateX(-50%)', width: 'min(92vw, 480px)',
          zIndex: 60 }}>
        <p className="tw-text-xs tw-font-semibold tw-text-muted">
          Step {stepIndex + 1} of {steps.length}
        </p>
        <p className="tw-font-semibold tw-mt-1" aria-live="polite">
          {step.instruction}
        </p>
        {!rect && (
          <p className="tw-text-sm tw-text-muted tw-mt-1">
            (That part of the workspace is not on screen right now —
            you can skip and practise freely.)
          </p>
        )}
        {message && (
          <p className="tw-text-sm tw-mt-2" role="status">{message}</p>
        )}
        {showHint && step.hints?.length > 0 && (
          <p className="tw-text-sm tw-mt-2 tw-bg-[#EEF2FF] tw-rounded-lg tw-p-2">
            💡 {step.hints[0]}
          </p>
        )}
        <div className="tw-flex tw-justify-between tw-mt-3">
          <button type="button" onClick={onSkip}
            className="tw-text-sm tw-font-semibold tw-text-muted tw-underline">
            Skip Tutorial
          </button>
          <span className="tw-text-xs tw-text-muted">
            Do the step on the real workspace to continue
          </span>
        </div>
      </div>
    </div>, document.body,
  );
}
