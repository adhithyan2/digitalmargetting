import React, { useEffect, useState } from 'react';
import {
  Button, Chip, Field, GlassCard, Notice, TextArea, TextInput,
} from './primitives';
import { getPracticeBrand, savePracticeBrand } from '../services/lasakApi';

// Reusable Practice Brand card (Module 01 through Module 18).
// Shows the student's saved fictional/local practice brand and lets them
// create or edit it via the live API. Never fakes saves when offline.
export default function PracticeBrandCard({
  brand: initialBrand = null,
  onSaved,
  compact = false,
  autoLoad = true,
  defaultEditing = false,
}) {
  const [brand, setBrand] = useState(initialBrand);
  const [editing, setEditing] = useState(defaultEditing);
  const [loading, setLoading] = useState(autoLoad && initialBrand == null);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState(null);
  const [form, setForm] = useState({
    name: initialBrand?.name || '',
    businessType: initialBrand?.businessType || '',
    city: initialBrand?.city || '',
    audience: initialBrand?.audience || '',
    offer: initialBrand?.offer || '',
    priceRange: initialBrand?.priceRange || '',
    description: initialBrand?.description || '',
  });

  useEffect(() => {
    if (initialBrand != null) {
      setBrand(initialBrand);
      setForm({
        name: initialBrand.name || '',
        businessType: initialBrand.businessType || '',
        city: initialBrand.city || '',
        audience: initialBrand.audience || '',
        offer: initialBrand.offer || '',
        priceRange: initialBrand.priceRange || '',
        description: initialBrand.description || '',
      });
      setLoading(false);
    }
  }, [initialBrand]);

  useEffect(() => {
    if (!autoLoad || initialBrand != null) return undefined;
    let cancelled = false;
    getPracticeBrand()
      .then((res) => {
        if (cancelled) return;
        const b = res.brand || null;
        setBrand(b);
        if (b) {
          setForm({
            name: b.name || '',
            businessType: b.businessType || '',
            city: b.city || '',
            audience: b.audience || '',
            offer: b.offer || '',
            priceRange: b.priceRange || '',
            description: b.description || '',
          });
        } else if (!compact) {
          setEditing(true);
        }
      })
      .catch(() => { /* silently stay editable/empty */ })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [autoLoad, initialBrand, compact]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (saving) return;
    if (!form.name.trim() || !form.businessType.trim() || !form.city.trim() || !form.audience.trim()) {
      setNotice({ tone: 'error', message: 'Fill in brand name, business type, city, and target audience.' });
      return;
    }
    setSaving(true);
    setNotice(null);
    try {
      const saved = await savePracticeBrand({
        name: form.name.trim(),
        businessType: form.businessType.trim(),
        city: form.city.trim(),
        audience: form.audience.trim(),
        offer: form.offer.trim(),
        priceRange: form.priceRange.trim(),
        description: form.description.trim(),
      });
      setBrand(saved.brand);
      setEditing(false);
      setNotice({ tone: 'success', message: 'Practice brand saved. All labs now personalize to this brand.' });
      if (onSaved) onSaved(saved.brand);
    } catch (err) {
      setNotice({ tone: 'error', message: err?.message || 'Could not save practice brand.' });
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <GlassCard className="tw-mb-4" aria-label="Practice brand">
        <p className="tw-text-sm tw-text-muted">Loading your practice brand…</p>
      </GlassCard>
    );
  }

  return (
    <GlassCard className="tw-mb-4" aria-label="Your practice brand">
      <div className="tw-flex tw-flex-wrap tw-items-start tw-gap-3">
        <div className="tw-flex-1 tw-min-w-[200px]">
          <p className="tw-flex tw-flex-wrap tw-items-center tw-gap-2 tw-mb-1">
            <Chip icon="bi-shop">Practice brand</Chip>
            {brand?.isDefault && <Chip icon="bi-flask" tone="tw-text-tertiary tw-border-tertiaryContainer">Default example — set yours</Chip>}
            {brand && !brand.isDefault && <Chip icon="bi-check-circle-fill" tone="tw-text-success tw-border-outlineVariant">Saved</Chip>}
          </p>
          {brand && !editing ? (
            <>
              <h3 className="tw-font-display tw-text-lg tw-font-bold">{brand.name}</h3>
              <p className="tw-text-sm tw-text-muted tw-mt-0.5">
                {brand.businessType} · {brand.city} · For {brand.audience}
                {brand.priceRange ? ` · ${brand.priceRange}` : ''}
              </p>
              {brand.offer && !compact && (
                <p className="tw-text-xs tw-text-muted tw-mt-1">
                  Core offer: <span className="tw-font-semibold tw-text-ink">{brand.offer}</span>
                </p>
              )}
            </>
          ) : !editing ? (
            <p className="tw-text-sm tw-text-muted tw-mt-1">
              Choose one real local business (cafe, gym, salon, tuition centre) or your own idea. Every hands-on lab uses it!
            </p>
          ) : null}
        </div>
        {!editing && (
          <Button variant="ghost" onClick={() => { setNotice(null); setEditing(true); }}>
            <i className={`bi ${brand && !brand.isDefault ? 'bi-pencil' : 'bi-plus-lg'}`} aria-hidden="true" />
            {brand && !brand.isDefault ? 'Edit brand' : 'Set practice brand'}
          </Button>
        )}
      </div>

      {editing && (
        <form onSubmit={handleSubmit} className="tw-grid tw-gap-3 tw-mt-4">
          <div className="tw-grid tw-gap-3 sm:tw-grid-cols-2">
            <Field label="Brand name *" htmlFor="pb-name">
              <TextInput id="pb-name" value={form.name} maxLength={120}
                placeholder="e.g. BrewBox Cafe"
                onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} />
            </Field>
            <Field label="Business type *" htmlFor="pb-type">
              <TextInput id="pb-type" value={form.businessType} maxLength={80}
                placeholder="e.g. Specialty cafe, Gym, Tuition centre"
                onChange={(e) => setForm((f) => ({ ...f, businessType: e.target.value }))} />
            </Field>
            <Field label="City *" htmlFor="pb-city">
              <TextInput id="pb-city" value={form.city} maxLength={80}
                placeholder="e.g. Coimbatore"
                onChange={(e) => setForm((f) => ({ ...f, city: e.target.value }))} />
            </Field>
            <Field label="Price range (optional)" htmlFor="pb-price">
              <TextInput id="pb-price" value={form.priceRange} maxLength={80}
                placeholder="e.g. ₹180–₹450"
                onChange={(e) => setForm((f) => ({ ...f, priceRange: e.target.value }))} />
            </Field>
          </div>
          <Field label="Target audience *" htmlFor="pb-audience">
            <TextInput id="pb-audience" value={form.audience} maxLength={240}
              placeholder="e.g. college students and IT professionals"
              onChange={(e) => setForm((f) => ({ ...f, audience: e.target.value }))} />
          </Field>
          {!compact && (
            <>
              <Field label="Main offer (optional)" htmlFor="pb-offer">
                <TextInput id="pb-offer" value={form.offer} maxLength={200}
                  placeholder="e.g. Free filter coffee with first brunch combo"
                  onChange={(e) => setForm((f) => ({ ...f, offer: e.target.value }))} />
              </Field>
              <Field label="Short description (optional)" htmlFor="pb-desc">
                <TextArea id="pb-desc" rows={2} value={form.description} maxLength={1000}
                  placeholder="What makes this business unique?"
                  onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))} />
              </Field>
            </>
          )}
          <div className="tw-flex tw-flex-wrap tw-gap-2">
            <Button type="submit" disabled={saving}>
              <i className={`bi ${saving ? 'bi-arrow-repeat tw-animate-spin' : 'bi-check2-circle'}`} aria-hidden="true" />
              {saving ? 'Saving…' : 'Save practice brand'}
            </Button>
            {brand && (
              <Button variant="ghost" onClick={() => setEditing(false)} disabled={saving}>
                Cancel
              </Button>
            )}
          </div>
        </form>
      )}
      {notice && <div className="tw-mt-3"><Notice tone={notice.tone}>{notice.message}</Notice></div>}
    </GlassCard>
  );
}
