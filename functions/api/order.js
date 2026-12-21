import { TIERS, json, verifyPayment } from '../_lib/payments.js';

const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/;

function clean(value, max) {
  return String(value == null ? '' : value).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
}

function validDate(text) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) return false;
  const d = new Date(text + 'T00:00:00Z');
  if (Number.isNaN(d.getTime()) || d.toISOString().slice(0, 10) !== text) return false;
  const year = d.getUTCFullYear();
  return year >= 1900 && d.getTime() <= Date.now();
}

export async function onRequestPost({ request, env }) {
  if (!env.PERSONAL_CODE_KV) return json({ ok: false, reason: 'storage_not_configured' }, 500);

  let body;
  try {
    body = await request.json();
  } catch (err) {
    return json({ ok: false, reason: 'bad_request' }, 400);
  }

  const reference = String(body.reference || '');
  const tier = String(body.tier || '');
  const payment = await verifyPayment(env, reference, tier);
  if (!payment.verified) return json({ ok: false, reason: payment.reason }, payment.status === 200 ? 403 : payment.status);

  const name = clean(body.name, 120);
  const email = clean(body.email, 200);
  const dob = clean(body.dob, 10);
  const place = clean(body.birthPlace, 160);
  const gender = clean(body.gender, 20);
  const timeKnown = body.timeKnown === true;
  const birthTime = timeKnown ? clean(body.birthTime, 5) : null;

  const problems = [];
  if (name.replace(/[^\p{L}]/gu, '').length < 2) problems.push('name');
  if (!EMAIL.test(email)) problems.push('email');
  if (!validDate(dob)) problems.push('dob');
  if (place.length < 2) problems.push('birthPlace');
  if (!['Male', 'Female', 'Prefer not to say'].includes(gender)) problems.push('gender');
  if (timeKnown && !/^([01]\d|2[0-3]):[0-5]\d$/.test(birthTime || '')) problems.push('birthTime');
  if (problems.length) return json({ ok: false, reason: 'invalid_fields', fields: problems }, 422);

  const key = 'order:' + reference;
  const existingRaw = await env.PERSONAL_CODE_KV.get(key);
  const existing = existingRaw ? JSON.parse(existingRaw) : null;
  if (existing && existing.status === 'delivered') return json({ ok: true, already: true });

  const now = new Date().toISOString();
  const order = {
    reference,
    tier,
    product: TIERS[tier].label,
    name,
    email,
    paymentEmail: payment.paymentEmail,
    dob,
    gender,
    birthTime,
    timeBasis: birthTime ? 'given' : 'sunrise',
    birthPlace: place,
    note: clean(body.note, 500),
    status: 'received',
    createdAt: existing ? existing.createdAt : now,
    updatedAt: now
  };
  await env.PERSONAL_CODE_KV.put(key, JSON.stringify(order));
  return json({ ok: true });
}
