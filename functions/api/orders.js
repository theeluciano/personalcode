import { json, sameSecret } from '../_lib/payments.js';

function authorised(request, env) {
  if (!env.ADMIN_KEY) return false;
  const header = request.headers.get('Authorization') || '';
  const token = header.startsWith('Bearer ') ? header.slice(7).trim() : '';
  return sameSecret(token, env.ADMIN_KEY);
}

export async function onRequestGet({ request, env }) {
  if (!authorised(request, env)) return json({ ok: false, reason: 'unauthorized' }, 401);
  if (!env.PERSONAL_CODE_KV) return json({ ok: false, reason: 'storage_not_configured' }, 500);

  const orders = [];
  let cursor;
  do {
    const page = await env.PERSONAL_CODE_KV.list({ prefix: 'order:', cursor });
    for (const item of page.keys) {
      const raw = await env.PERSONAL_CODE_KV.get(item.name);
      if (raw) orders.push(JSON.parse(raw));
    }
    cursor = page.list_complete ? undefined : page.cursor;
  } while (cursor);

  orders.sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
  return json({ ok: true, orders });
}

export async function onRequestPost({ request, env }) {
  if (!authorised(request, env)) return json({ ok: false, reason: 'unauthorized' }, 401);
  if (!env.PERSONAL_CODE_KV) return json({ ok: false, reason: 'storage_not_configured' }, 500);

  let body;
  try {
    body = await request.json();
  } catch (err) {
    return json({ ok: false, reason: 'bad_request' }, 400);
  }
  const status = body.status === 'received' ? 'received' : 'delivered';
  const key = 'order:' + String(body.reference || '');
  const raw = await env.PERSONAL_CODE_KV.get(key);
  if (!raw) return json({ ok: false, reason: 'not_found' }, 404);

  const order = JSON.parse(raw);
  order.status = status;
  order.updatedAt = new Date().toISOString();
  await env.PERSONAL_CODE_KV.put(key, JSON.stringify(order));
  return json({ ok: true, order });
}
