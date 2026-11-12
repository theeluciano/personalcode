# Personal Code

Static site for Cloudflare Pages with four server functions. No build step.

Build command: leave blank. Output directory: `/`.

## Files
- `index.html` homepage, free preview, prices and Paystack links
- `thankyou.html` checks the payment, collects birth details, queues the order
- `privacy.html`, `terms.html` policy pages
- `admin.html` private order queue (needs your admin key)
- `functions/api/verify.js` confirms a Paystack payment server-side
- `functions/api/order.js` stores a verified order
- `functions/api/orders.js` lists and marks orders (admin key only)
- `functions/_lib/payments.js` shared prices and verification

## Cloudflare settings (Pages project > Settings)
1. Environment variables, both as Secret: `PAYSTACK_SECRET_KEY` and `ADMIN_KEY` (a long random phrase you invent).
2. Functions > KV namespace bindings: variable name `PERSONAL_CODE_KV`, bound to a KV namespace you create under Workers & Pages > KV.
3. Redeploy after saving.

## Paystack settings (each of the four payment pages)
Type: one-time Payment. Amount: fixed, in USD.

| Page | Amount | Redirect URL |
|---|---|---|
| core-code | $50 | https://personalcode.org/thankyou.html?tier=core |
| signature-code | $100 | https://personalcode.org/thankyou.html?tier=signature |
| deep-code | $150 | https://personalcode.org/thankyou.html?tier=deep |
| tdp49dlj-j (Seal) | $200 | https://personalcode.org/thankyou.html?tier=seal |

If prices change, edit `functions/_lib/payments.js` (amounts are in cents) and the homepage.
