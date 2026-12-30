import React, { useEffect, useState } from 'react';
import AppShell from '../components/AppShell';
import {
  createBatch, generateRecommendations, getBatches, getMaterials,
  getRecommendations, getStaffInsights, staffAssistantChat,
  updateMaterial, updateRecommendation, uploadMaterial,
} from '../services/lasakApi';

export function StaffAssistant() {
  const [insights, setInsights] = useState(null);
  const [recs, setRecs] = useState([]);
  const [materials, setMaterials] = useState([]);
  const [batches, setBatches] = useState([]);
  const [question, setQuestion] = useState('Who is struggling and needs practice?');
  const [answer, setAnswer] = useState('');
  const [batchName, setBatchName] = useState('');
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  const load = async () => {
    try {
      const [i, r, m, b] = await Promise.all([
        getStaffInsights(), getRecommendations(), getMaterials(), getBatches(),
      ]);
      setInsights(i); setRecs(r.recommendations || []);
      setMaterials(m.materials || []); setBatches(b.batches || []);
    } catch (e) { setError(e.message || 'Staff access required'); }
  };
  useEffect(() => { load(); }, []);

  const act = async (fn, msg) => {
    try { await fn(); setNotice(msg); await load(); }
    catch (e) { setError(e.message || 'Action failed'); }
  };

  return (
    <AppShell>
      <h1 className="tw-font-display tw-text-3xl tw-font-bold tw-text-ink">AI Staff Assistant</h1>
      <p className="tw-text-muted tw-mt-1">
        Deterministic answers from real platform data — no AI key needed.
        Recommendations are drafts: staff approve, edit, reject or assign.
        Nothing is auto-assigned or auto-published.
      </p>
      {error && <p role="alert" className="tw-mt-3 tw-text-red-700">{error}</p>}
      {notice && <p className="tw-mt-3 tw-text-green-700">{notice}</p>}

      <section className="lasak-glass tw-rounded-2xl tw-p-5 tw-mt-5" aria-label="Ask the staff assistant">
        <h2 className="tw-font-bold tw-text-lg tw-text-ink">Ask about your students</h2>
        <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-3">
          <input aria-label="Question" value={question}
            onChange={(e) => setQuestion(e.target.value)}
            className="tw-flex-1 tw-min-w-[240px] tw-min-h-[44px] tw-px-3 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant" />
          <button type="button" className="tw-min-h-[44px] tw-px-4 tw-rounded-xl tw-bg-primary tw-text-white tw-font-semibold"
            onClick={() => act(async () => {
              const r = await staffAssistantChat(question); setAnswer(r.answer);
            }, '')}>Ask</button>
        </div>
        {answer && <p className="tw-mt-3 tw-text-ink">{answer}</p>}
      </section>

      {insights && (
        <section className="tw-grid md:tw-grid-cols-3 tw-gap-4 tw-mt-4" aria-label="Insights">
          <div className="lasak-glass tw-rounded-2xl tw-p-5">
            <h2 className="tw-font-bold tw-text-ink">Struggling students</h2>
            <ul className="tw-mt-2 tw-text-sm tw-text-muted">
              {insights.strugglingStudents.map((s) => (
                <li key={s.studentId}>{s.name} — avg {s.averageScore}%, {s.failedAttempts} failed</li>
              ))}
              {!insights.strugglingStudents.length && <li>None from current attempts.</li>}
            </ul>
          </div>
          <div className="lasak-glass tw-rounded-2xl tw-p-5">
            <h2 className="tw-font-bold tw-text-ink">Lowest lab success</h2>
            <ul className="tw-mt-2 tw-text-sm tw-text-muted">
              {insights.lowestSuccessLabs.map((l) => (
                <li key={l.labId}>{l.labTitle} — {l.successRate}% pass</li>
              ))}
              {!insights.lowestSuccessLabs.length && <li>No lab attempts yet.</li>}
            </ul>
          </div>
          <div className="lasak-glass tw-rounded-2xl tw-p-5">
            <h2 className="tw-font-bold tw-text-ink">Common mistakes</h2>
            <ul className="tw-mt-2 tw-text-sm tw-text-muted">
              {insights.commonMistakes.map((m) => (
                <li key={m.criterion}>{m.criterion} ×{m.count}</li>
              ))}
              {!insights.commonMistakes.length && <li>None recorded yet.</li>}
            </ul>
          </div>
        </section>
      )}

      <section className="lasak-glass tw-rounded-2xl tw-p-5 tw-mt-4" aria-label="Remedial recommendations">
        <div className="tw-flex tw-flex-wrap tw-items-center tw-gap-3">
          <h2 className="tw-font-bold tw-text-lg tw-text-ink">Remedial recommendations</h2>
          <button type="button" className="tw-min-h-[44px] tw-px-4 tw-rounded-xl tw-bg-primary tw-text-white tw-font-semibold"
            onClick={() => act(generateRecommendations, 'Draft recommendations generated — review before assigning.')}>
            Generate drafts
          </button>
        </div>
        <ul className="tw-mt-3 tw-space-y-3">
          {recs.map((r) => (
            <li key={r.id} className="tw-border tw-border-solid tw-border-outlineVariant tw-rounded-xl tw-p-3">
              <p className="tw-font-semibold tw-text-ink">{r.title} <span className="tw-text-muted">({r.status})</span></p>
              <p className="tw-text-sm tw-text-muted">{r.reason}</p>
              <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-2">
                {r.status === 'draft' && <>
                  <button type="button" onClick={() => act(() => updateRecommendation(r.id, { action: 'approve' }), 'Approved.')}>Approve</button>
                  <button type="button" onClick={() => act(() => updateRecommendation(r.id, { action: 'reject' }), 'Rejected.')}>Reject</button>
                </>}
                {r.status === 'approved' && (
                  <button type="button" onClick={() => act(() => updateRecommendation(r.id, { action: 'assign' }), 'Assigned as remedial assignment.')}>Assign</button>
                )}
              </div>
            </li>
          ))}
          {!recs.length && <li className="tw-text-muted tw-text-sm">No recommendations yet.</li>}
        </ul>
      </section>

      <section className="lasak-glass tw-rounded-2xl tw-p-5 tw-mt-4" aria-label="Course materials">
        <h2 className="tw-font-bold tw-text-lg tw-text-ink">Course materials</h2>
        <p className="tw-text-sm tw-text-muted">Upload PDF/TXT/MD/DOCX (max 10 MB). Text is extracted and topic/assignment drafts suggested — staff approve before publish.</p>
        <input type="file" accept=".pdf,.txt,.md,.docx" aria-label="Upload course material"
          className="tw-mt-3"
          onChange={(e) => e.target.files?.[0] && act(() => uploadMaterial(e.target.files[0]), 'Material uploaded as draft.')} />
        <ul className="tw-mt-3 tw-space-y-2 tw-text-sm">
          {materials.map((m) => (
            <li key={m.id} className="tw-flex tw-flex-wrap tw-gap-2 tw-items-center">
              <span className="tw-text-ink">{m.filename} ({m.status}, {m.extractedChars} chars)</span>
              {m.status === 'draft' && <button type="button" onClick={() => act(() => updateMaterial(m.id, { action: 'approve' }), 'Material approved.')}>Approve</button>}
              {m.status === 'approved' && <button type="button" onClick={() => act(() => updateMaterial(m.id, { action: 'publish' }), 'Material published.')}>Publish</button>}
            </li>
          ))}
        </ul>
      </section>

      <section className="lasak-glass tw-rounded-2xl tw-p-5 tw-mt-4" aria-label="Batches">
        <h2 className="tw-font-bold tw-text-lg tw-text-ink">Batches</h2>
        <div className="tw-flex tw-flex-wrap tw-gap-2 tw-mt-3">
          <input aria-label="Batch name" value={batchName}
            onChange={(e) => setBatchName(e.target.value)} placeholder="Batch name"
            className="tw-min-h-[44px] tw-px-3 tw-rounded-xl tw-border tw-border-solid tw-border-outlineVariant" />
          <button type="button" className="tw-min-h-[44px] tw-px-4 tw-rounded-xl tw-bg-primary tw-text-white tw-font-semibold"
            onClick={() => batchName && act(async () => { await createBatch(batchName); setBatchName(''); }, 'Batch created.')}>
            Create batch
          </button>
        </div>
        <ul className="tw-mt-3 tw-text-sm tw-text-muted">
          {batches.map((b) => (
            <li key={b.id}>{b.name} — {b.studentIds.length} students, {b.topicIds.length} topics ({b.status})</li>
          ))}
          {!batches.length && <li>No batches yet.</li>}
        </ul>
      </section>
    </AppShell>
  );
}
export default StaffAssistant;
