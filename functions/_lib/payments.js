export const TIERS = {
  core: { label: 'Core Code', amount: 5000 },
  signature: { label: 'Signature Code', amount: 10000 },
  deep: { label: 'Deep Code', amount: 15000 },
  seal: { label: 'Black & Gold Seal', amount: 20000 }
};

export const CURRENCY = 'USD';

export function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }
  });
}

export function validReference(reference) {
  return typeof reference === 'string' && /^[A-Za-z0-9_.=-]{6,100}$/.test(reference);
}

export async function verifyPayment(env, reference, tier) {
  if (!validReference(reference) || !Object.prototype.hasOwnProperty.call(TIERS, tier)) {
    return { verified: false, reason: 'missing_or_invalid_params', status: 400 };
  }
  if (!env.PAYSTACK_SECRET_KEY) {
    return { verified: false, reason: 'server_not_configured', status: 500 };
  }
  let response;
  try {
    response = await fetch(
      'https://api.paystack.co/transaction/verify/' + encodeURIComponent(reference),
      { headers: { Authorization: 'Bearer ' + env.PAYSTACK_SECRET_KEY } }
    );
  } catch (err) {
    return { verified: false, reason: 'paystack_unreachable', status: 502 };
  }
  if (!response.ok) {
    return { verified: false, reason: 'transaction_not_confirmed', status: 200 };
  }
  const body = await response.json();
  const tx = body && body.data;
  const confirmed = Boolean(
    body && body.status === true && tx && tx.status === 'success' &&
    tx.currency === CURRENCY && tx.amount === TIERS[tier].amount
  );
  if (!confirmed) {
    return { verified: false, reason: 'transaction_not_confirmed', status: 200 };
  }
  return {
    verified: true,
    reason: null,
    status: 200,
    paymentEmail: tx.customer && tx.customer.email ? String(tx.customer.email) : null
  };
}

export function sameSecret(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}
