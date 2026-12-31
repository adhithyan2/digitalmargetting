import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { TUTOR_SOURCE_LABELS } from '../services/lasakApi';

// Matches frontend/src/lasak/services/lasakApi.js base URL + auth token
// conventions without modifying lasakApi.js (its tutor wrappers omit
// `section`, `label`, and `citations`).
const API_BASE = (import.meta.env?.VITE_API_URL || 'http://127.0.0.1:5000/api').replace(/\/+$/, '');
const CREATE_TIMEOUT_MS = 10000;
const MESSAGE_TIMEOUT_MS = 35000;

const NOTE_TEXT = "Hints and explanations only — the tutor won't give final simulation answers.";

const SOURCE_CHIP_STYLES = {
  ai: {
    icon: 'bi-robot',
    className: 'tw-text-[#15803D] tw-border-[#BBF7D0] tw-bg-[#F0FDF4]',
  },
  demo_lesson: {
    icon: 'bi-flask',
    className: 'tw-text-[#0F766E] tw-border-[#99F6E4] tw-bg-[#F0FDF9]',
  },
  guardrail: {
    icon: 'bi-shield-check',
    className: 'tw-text-[#B45309] tw-border-[#FDE68A] tw-bg-[#FFFBEB]',
  },
  unavailable: {
    icon: 'bi-cloud-slash',
    className: 'tw-text-[#B91C1C] tw-border-[#FECACA] tw-bg-[#FEF2F2]',
  },
  default: {
    icon: 'bi-info-circle',
    className: 'tw-text-[#4F46E5] tw-border-[#C7D2FE] tw-bg-[#EEF2FF]',
  },
};

function getAuthToken() {
  try {
    return localStorage.getItem('token') || sessionStorage.getItem('token');
  } catch {
    return null;
  }
}

async function tutorRequest(path, body, timeoutMs) {
  const token = getAuthToken();
  if (!token) {
    throw new Error('Please sign in to use the AI Tutor (no auth token found).');
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      signal: controller.signal,
      headers: {
        Authorization: `Bearer ${token}`,
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    });
  } catch (error) {
    if (error?.name === 'AbortError') {
      throw new Error('The AI Tutor took too long to respond.');
    }
    throw new Error('Could not reach the AI Tutor service.');
  } finally {
    clearTimeout(timer);
  }

  const text = await response.text().catch(() => '');
  let payload = null;
  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = null;
    }
  }

  if (!response.ok) {
    const detail = payload?.error || payload?.message || payload?.reply
      || `AI Tutor request failed (${response.status}).`;
    throw new Error(detail);
  }
  if (!payload || typeof payload !== 'object') {
    throw new Error('The AI Tutor returned an empty response.');
  }
  return payload;
}

function normalizeCitations(raw) {
  if (!Array.isArray(raw)) return [];
  return raw
    .map((item) => {
      if (!item || typeof item !== 'object') return null;
      const label = typeof item.label === 'string' ? item.label.trim() : '';
      const source = typeof item.source === 'string' ? item.source.trim() : '';
      if (!label && !source) return null;
      return { label, source };
    })
    .filter(Boolean);
}

function SourceChip({ source, label }) {
  const text = (typeof label === 'string' && label.trim())
    || (source && TUTOR_SOURCE_LABELS[source])
    || (typeof source === 'string' && source.trim())
    || '';
  if (!text) return null;
  const style = SOURCE_CHIP_STYLES[source] || SOURCE_CHIP_STYLES.default;
  return (
    <span
      className={`tw-inline-flex tw-items-center tw-gap-1 tw-px-2.5 tw-py-0.5 tw-rounded-full tw-border tw-border-solid tw-text-[11px] tw-font-semibold ${style.className}`}
    >
      <i className={`bi ${style.icon}`} aria-hidden="true" />
      <span>{text}</span>
    </span>
  );
}

export default function TutorHelp({
  topicId,
  moduleId,
  section = 'learn',
  topicTitle = '',
}) {
  const [open, setOpen] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastFailedText, setLastFailedText] = useState(null);

  const triggerRef = useRef(null);
  const textareaRef = useRef(null);
  const messagesEndRef = useRef(null);
  const wasOpenRef = useRef(false);

  const sectionLabel = section === 'practice' ? 'Practice' : 'Learn';
  const dialogLabel = topicTitle
    ? `AI Tutor help for ${topicTitle}`
    : 'AI Tutor help';

  // Reset conversation thread when switching to a different topic/module.
  useEffect(() => {
    setConversationId(null);
    setMessages([]);
    setError(null);
    setLastFailedText(null);
  }, [topicId, moduleId]);

  const closePanel = useCallback(() => {
    setOpen(false);
  }, []);

  // Close on Escape while open, and manage focus on open/close.
  useEffect(() => {
    if (open) {
      wasOpenRef.current = true;
      const frame = requestAnimationFrame(() => {
        textareaRef.current?.focus();
      });
      const onKeyDown = (event) => {
        if (event.key === 'Escape') {
          event.preventDefault();
          closePanel();
        }
      };
      document.addEventListener('keydown', onKeyDown);
      return () => {
        cancelAnimationFrame(frame);
        document.removeEventListener('keydown', onKeyDown);
      };
    }
    if (wasOpenRef.current) {
      wasOpenRef.current = false;
      triggerRef.current?.focus();
    }
    return undefined;
  }, [open, closePanel]);

  useEffect(() => {
    if (open) {
      messagesEndRef.current?.scrollIntoView({ block: 'nearest' });
    }
  }, [messages, loading, open]);

  const sendMessage = useCallback(async (rawText, { isRetry = false } = {}) => {
    const text = (rawText ?? '').trim();
    if (!text || loading) return;

    setError(null);
    setLastFailedText(null);
    if (!isRetry) {
      setMessages((prev) => [
        ...prev,
        { id: `user-${Date.now()}`, role: 'user', content: text },
      ]);
      setDraft('');
    }
    setLoading(true);

    try {
      let activeConversationId = conversationId;
      if (!activeConversationId) {
        const created = await tutorRequest(
          '/lasak/tutor/conversations',
          {
            topicId: topicId != null && topicId !== '' ? topicId : undefined,
            moduleId: moduleId != null && moduleId !== '' ? moduleId : undefined,
          },
          CREATE_TIMEOUT_MS,
        );
        activeConversationId = created?.conversation?.id ?? created?.id ?? null;
        if (!activeConversationId) {
          throw new Error('Could not start a tutor conversation.');
        }
        setConversationId(activeConversationId);
      }

      const payload = await tutorRequest(
        `/lasak/tutor/conversations/${encodeURIComponent(activeConversationId)}/messages`,
        {
          message: text,
          topicId: topicId != null && topicId !== '' ? topicId : undefined,
          moduleId: moduleId != null && moduleId !== '' ? moduleId : undefined,
          section: section === 'practice' ? 'practice' : 'learn',
        },
        MESSAGE_TIMEOUT_MS,
      );

      const rawMessage = payload.message && typeof payload.message === 'object'
        ? payload.message
        : null;
      const content = payload.reply
        ?? rawMessage?.content
        ?? rawMessage?.body
        ?? rawMessage?.text
        ?? payload.content
        ?? '';
      const source = payload.source ?? rawMessage?.source ?? null;
      const label = payload.label ?? rawMessage?.label ?? null;
      const citations = normalizeCitations(
        payload.citations ?? rawMessage?.citations,
      );

      setMessages((prev) => [
        ...prev,
        {
          id: payload.messageId ?? rawMessage?.id ?? `assistant-${Date.now()}`,
          role: 'assistant',
          content: String(content || 'No reply text was returned.'),
          source,
          label,
          citations,
        },
      ]);
    } catch (err) {
      setError(err?.message || 'Could not send your message.');
      setLastFailedText(text);
    } finally {
      setLoading(false);
    }
  }, [conversationId, loading, moduleId, section, topicId]);

  const handleSubmit = (event) => {
    event.preventDefault();
    sendMessage(draft);
  };

  const handleTextareaKeyDown = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      sendMessage(draft);
    }
  };

  return (
    <>
      <button
        ref={triggerRef}
        type="button"
        onClick={() => setOpen(true)}
        aria-haspopup="dialog"
        aria-expanded={open}
        className="tw-inline-flex tw-items-center tw-justify-center tw-gap-2 tw-min-h-[40px] tw-px-4 tw-py-2 tw-rounded-xl tw-border tw-border-solid tw-border-[#4F46E5] tw-bg-[#4F46E5] tw-text-white tw-text-sm tw-font-semibold tw-shadow-sm hover:tw-bg-[#4338CA] tw-cursor-pointer tw-transition-colors"
      >
        <i className="bi bi-robot" aria-hidden="true" />
        <span>Ask AI Tutor</span>
      </button>

      {open && createPortal(
        <div
          className="tw-fixed tw-inset-0 tw-z-[1050] tw-flex tw-justify-end"
          style={{ fontFamily: 'Inter, system-ui, -apple-system, sans-serif' }}
        >
          {/* Backdrop */}
          <div
            aria-hidden="true"
            onClick={closePanel}
            className="tw-fixed tw-inset-0 tw-bg-[#0F172A]/40"
          />

          {/* Slide-over panel */}
          <div
            role="dialog"
            aria-modal="true"
            aria-label={dialogLabel}
            className="tw-relative tw-z-10 tw-flex tw-flex-col tw-w-full sm:tw-max-w-md tw-h-full tw-bg-white tw-text-[#0F172A] tw-border-0 sm:tw-border-l sm:tw-border-solid tw-border-[#E2E8F0] tw-shadow-2xl"
          >
            {/* Header */}
            <div className="tw-flex tw-items-start tw-justify-between tw-gap-3 tw-px-5 tw-py-4 tw-border-0 tw-border-b tw-border-solid tw-border-[#E2E8F0] tw-bg-white">
              <div className="tw-min-w-0">
                <div className="tw-flex tw-items-center tw-gap-2">
                  <span
                    className="tw-inline-flex tw-items-center tw-justify-center tw-w-8 tw-h-8 tw-rounded-xl tw-bg-[#EEF2FF] tw-text-[#4F46E5] tw-shrink-0"
                    aria-hidden="true"
                  >
                    <i className="bi bi-robot" />
                  </span>
                  <h2 className="tw-m-0 tw-text-base tw-font-bold tw-text-[#0F172A]">
                    AI Tutor
                  </h2>
                  <span className="tw-inline-flex tw-items-center tw-px-2 tw-py-0.5 tw-rounded-full tw-border tw-border-solid tw-border-[#C7D2FE] tw-bg-[#EEF2FF] tw-text-[#4F46E5] tw-text-[11px] tw-font-semibold">
                    {sectionLabel}
                  </span>
                </div>
                {topicTitle && (
                  <p className="tw-m-0 tw-mt-1 tw-text-xs tw-text-[#475569] tw-truncate">
                    {topicTitle}
                  </p>
                )}
              </div>
              <button
                type="button"
                onClick={closePanel}
                aria-label="Close AI Tutor"
                className="tw-inline-flex tw-items-center tw-justify-center tw-w-9 tw-h-9 tw-shrink-0 tw-rounded-xl tw-border tw-border-solid tw-border-[#E2E8F0] tw-bg-white tw-text-[#475569] hover:tw-text-[#0F172A] hover:tw-bg-[#F8FAFC] tw-cursor-pointer"
              >
                <i className="bi bi-x-lg" aria-hidden="true" />
              </button>
            </div>

            {/* Guardrail note */}
            <div className="tw-px-5 tw-py-2.5 tw-bg-[#EEF2FF] tw-border-0 tw-border-b tw-border-solid tw-border-[#E2E8F0]">
              <p className="tw-m-0 tw-text-xs tw-font-medium tw-text-[#4338CA] tw-flex tw-items-start tw-gap-2">
                <i className="bi bi-info-circle tw-mt-0.5 tw-shrink-0" aria-hidden="true" />
                <span>{NOTE_TEXT}</span>
              </p>
            </div>

            {/* Messages */}
            <div
              className="tw-flex-1 tw-overflow-y-auto tw-px-5 tw-py-4 tw-flex tw-flex-col tw-gap-3 tw-bg-[#F8FAFC]"
              aria-live="polite"
              aria-label="Tutor messages"
            >
              {messages.length === 0 && !loading && !error && (
                <div className="tw-rounded-2xl tw-border tw-border-solid tw-border-[#E2E8F0] tw-bg-white tw-p-4 tw-text-center tw-my-auto">
                  <i
                    className="bi bi-chat-dots tw-text-2xl tw-text-[#4F46E5]"
                    aria-hidden="true"
                  />
                  <p className="tw-m-0 tw-mt-2 tw-text-sm tw-font-semibold tw-text-[#0F172A]">
                    Ask a question about this topic
                  </p>
                  <p className="tw-m-0 tw-mt-1 tw-text-xs tw-text-[#475569]">
                    Share what you are stuck on to get a clear explanation or hint.
                  </p>
                </div>
              )}

              {messages.map((msg) => {
                const isUser = msg.role === 'user';
                return (
                  <div
                    key={msg.id}
                    className={`tw-rounded-2xl tw-border tw-border-solid tw-px-3.5 tw-py-3 tw-text-sm tw-shadow-sm ${
                      isUser
                        ? 'tw-self-end tw-max-w-[88%] tw-bg-[#4F46E5] tw-border-[#4F46E5] tw-text-white'
                        : 'tw-self-start tw-max-w-[92%] tw-bg-white tw-border-[#E2E8F0] tw-text-[#0F172A]'
                    }`}
                  >
                    <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-1.5 tw-mb-1">
                      <span
                        className={`tw-text-xs tw-font-semibold ${
                          isUser ? 'tw-text-white/90' : 'tw-text-[#0F172A]'
                        }`}
                      >
                        {isUser ? 'You' : 'Tutor'}
                      </span>
                      {!isUser && (msg.label || msg.source) && (
                        <SourceChip source={msg.source} label={msg.label} />
                      )}
                    </div>

                    <p className="tw-m-0 tw-whitespace-pre-wrap tw-break-words tw-leading-relaxed">
                      {msg.content}
                    </p>

                    {!isUser && msg.citations?.length > 0 && (
                      <div className="tw-mt-2.5 tw-pt-2 tw-border-0 tw-border-t tw-border-solid tw-border-[#E2E8F0]">
                        <p className="tw-m-0 tw-text-xs tw-font-semibold tw-text-[#475569] tw-mb-1">
                          Sources:
                        </p>
                        <ul className="tw-m-0 tw-p-0 tw-list-none tw-grid tw-gap-1">
                          {msg.citations.map((citation, idx) => (
                            <li
                              key={`${msg.id}-cite-${idx}`}
                              className="tw-text-xs tw-text-[#475569] tw-flex tw-flex-wrap tw-items-center tw-gap-1.5"
                            >
                              <i
                                className="bi bi-bookmark tw-text-[#4F46E5]"
                                aria-hidden="true"
                              />
                              <span className="tw-font-medium tw-text-[#0F172A]">
                                {citation.label || citation.source}
                              </span>
                              {citation.label && citation.source && (
                                <span className="tw-text-[#64748B]">
                                  ({citation.source})
                                </span>
                              )}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                );
              })}

              {loading && (
                <div
                  role="status"
                  className="tw-self-start tw-inline-flex tw-items-center tw-gap-2 tw-rounded-2xl tw-border tw-border-solid tw-border-[#E2E8F0] tw-bg-white tw-px-3.5 tw-py-2.5 tw-text-xs tw-font-medium tw-text-[#475569]"
                >
                  <i className="bi bi-arrow-repeat tw-animate-spin tw-text-[#4F46E5]" aria-hidden="true" />
                  <span>Thinking…</span>
                </div>
              )}

              {error && (
                <div
                  role="alert"
                  className="tw-rounded-2xl tw-border tw-border-solid tw-border-[#FECACA] tw-bg-[#FEF2F2] tw-px-3.5 tw-py-3 tw-text-xs tw-text-[#B91C1C]"
                >
                  <p className="tw-m-0 tw-font-semibold tw-flex tw-items-start tw-gap-2">
                    <i className="bi bi-exclamation-triangle tw-mt-0.5 tw-shrink-0" aria-hidden="true" />
                    <span>{error} Please retry your message.</span>
                  </p>
                  {lastFailedText && (
                    <button
                      type="button"
                      disabled={loading}
                      onClick={() => sendMessage(lastFailedText, { isRetry: true })}
                      className="tw-mt-2 tw-inline-flex tw-items-center tw-gap-1.5 tw-px-3 tw-py-1.5 tw-rounded-lg tw-border tw-border-solid tw-border-[#FCA5A5] tw-bg-white tw-text-[#B91C1C] tw-text-xs tw-font-semibold hover:tw-bg-[#FEE2E2] disabled:tw-opacity-50 tw-cursor-pointer"
                    >
                      <i className="bi bi-arrow-clockwise" aria-hidden="true" />
                      <span>Retry</span>
                    </button>
                  )}
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>

            {/* Composer */}
            <form
              onSubmit={handleSubmit}
              className="tw-px-5 tw-py-4 tw-border-0 tw-border-t tw-border-solid tw-border-[#E2E8F0] tw-bg-white tw-grid tw-gap-2.5"
            >
              <label
                htmlFor="lasak-tutor-help-input"
                className="tw-sr-only"
              >
                Ask the AI Tutor a question
              </label>
              <textarea
                ref={textareaRef}
                id="lasak-tutor-help-input"
                rows={3}
                value={draft}
                disabled={loading}
                onChange={(e) => setDraft(e.target.value)}
                onKeyDown={handleTextareaKeyDown}
                placeholder="Ask for a hint or explanation…"
                className="tw-w-full tw-box-border tw-resize-none tw-rounded-xl tw-border tw-border-solid tw-border-[#E2E8F0] tw-bg-[#F8FAFC] tw-px-3 tw-py-2.5 tw-text-sm tw-text-[#0F172A] focus:tw-outline-none focus:tw-border-[#4F46E5] focus:tw-bg-white disabled:tw-opacity-60"
              />
              <div className="tw-flex tw-items-center tw-justify-between tw-gap-2">
                <span className="tw-text-[11px] tw-text-[#64748B]">
                  Enter to send · Shift+Enter for newline
                </span>
                <button
                  type="submit"
                  disabled={loading || !draft.trim()}
                  className="tw-inline-flex tw-items-center tw-justify-center tw-gap-1.5 tw-min-h-[38px] tw-px-4 tw-py-1.5 tw-rounded-xl tw-border tw-border-solid tw-border-[#4F46E5] tw-bg-[#4F46E5] tw-text-white tw-text-sm tw-font-semibold hover:tw-bg-[#4338CA] disabled:tw-opacity-50 tw-cursor-pointer tw-transition-colors"
                >
                  <i className="bi bi-send" aria-hidden="true" />
                  <span>{loading ? 'Sending…' : 'Send'}</span>
                </button>
              </div>
            </form>
          </div>
        </div>,
        document.body,
      )}
    </>
  );
}
