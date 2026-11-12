import { json, verifyPayment } from '../_lib/payments.js';

export async function onRequestGet({ request, env }) {
  const params = new URL(request.url).searchParams;
  const result = await verifyPayment(env, params.get('reference'), params.get('tier'));
  return json({ verified: result.verified, reason: result.reason }, result.status);
}
