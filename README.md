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

## Branding and assets

- `assets/` holds the logo icon (transparent PNG, 128/256/512), the banner used above the footer, the social share image (`og-image.jpg`, 1200x630), favicons, touch icons and `logo-full.png`.
- `favicon.ico` sits at the site root so browsers find it automatically; `manifest.webmanifest` names the site and icons.
- Share previews and the search logo point to `https://personalcode.org/`. If your final domain is `.com`, replace that address in `index.html` (the `canonical`, `og:` and `twitter:` lines and the JSON-LD block).
- Palette: near-black `#07060B` page, violet glow at the top of each page, gold `#C9A55B` (taken from the logo), ivory `#F3EEE4` text. Colours are CSS variables at the top of each page.

## Homepage structure and contact

- The homepage has the free preview form (name, date of birth, gender with three options only, optional birth time and place), a short "What is Personal Code?" section covering privacy and the reflection-only promise, and the four packages. Each package shows its name and price; tapping the price opens a one-paragraph description and the buy button.
- To change a package description, edit the paragraph inside its `pk-panel` block in `index.html`.
- Gender is also collected on the thank-you page and stored with each order (`Male`, `Female` or `Prefer not to say`). It shows in `admin.html`.
- Support email used throughout: personalcodesupport@gmail.com (search the files for it if it ever changes).

## Theme

The wallpaper is two original line-art tiles (`assets/pattern-violet.svg`, `assets/pattern-bronze.svg`) laid over the black page by `assets/theme.css`, violet fading out toward the bottom and bronze fading in. To soften or strengthen it, change the two `opacity` values in `assets/theme.css`; to remove it, delete the `theme.css` link line from the four pages.

## Automatic documents (Core, Signature, Deep)

Three more functions power the one-tap flow: `functions/api/generate.js` (start), `job.js` (progress) and `download.js` (the PDF). They need two more settings in Cloudflare (Settings > Variables and Secrets):

- `ENGINE_URL`: the address of the reading service (no slash at the end).
- `ENGINE_KEY`: the shared secret, the same value as on the service.

Without them the thank-you page quietly falls back to the old "we are preparing your document" message, so you can deploy the site first. The Seal always stays manual. The setup for the reading service is in the engine package's README.
