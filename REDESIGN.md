# avodahsoft.com redesign: where things stand

Started 2026-10-10. **Nothing is committed, pushed or deployed.** The user asked:
design the site to look premium and professional (not "vibe coded"), change the
design only, **don't commit, don't deploy, don't break anything** (App Store
links, the app pages, privacy and terms pages, the contact form, auth links).

## Status

**2026-11-04, built, not committed or deployed:** MacBook frame for Lector (`.laptop`, lid opens on arrival) in the hero, tile and story; films in macOS windows (`.window`); dark mode (system plus nav toggle, `html[data-theme]`, set in `<head>` before paint); GigPal phones fan out, pointer light on stages, `@view-transition`; pinned "How we work" on home (wide screens with motion); tiles tilt towards the pointer. Checked with playwright-cli: 12 pages at 1440 and 375, light and dark, no overflow, console clean, 60 fps scrolling. Waiting on Samuel's go-ahead to commit and deploy.

**2026-11-04, App Store auto-counts (same batch):** `build.py` asks Apple at build time (iTunes lookup, developer 6806029749) which apps are live and caches the ids in `appstore.json`; that drives the chips, store buttons, the facts (on the App Store / products / platforms) and the "available now / on the way" lines. Android is in every platform list. A new app going live shows after the next `python3 build.py` and deploy.

- [x] Read the whole codebase (below)
- [x] Looked at apple.com and awwwards.com/websites/technology for direction
- [x] Looked at siteinspire corporate, culturedcode.com/things (closest match: indie Apple
      app studio, light, icon + product big) and linear.app (motion)
- [x] Wrote the new design system: `public/assets/site.css` and `public/assets/site.js`
- [x] Reworked every page in `build.py` with the new copy; legal text checked identical
      (original saved in the session scratchpad as `build.orig.py`)
- [x] Added `/services` page (and to sitemap); Kilojo icon copied to `public/img/kilojo/icon.png`
- [x] Local preview: `.claude/launch.json` "site-preview" runs a small Python server on
      port 8788 (script lives in the session scratchpad; recreate it if that is gone:
      it serves `public/`, maps `/x` to `x.html`, and 404.html otherwise)
- [x] Home page looks right on desktop (hero, realistic phones on the GigPal stage)
- [x] **Logo**: user chose concept 1, the two-stroke mark; on 2026-10-14 it went into a seal (a maker's mark: circle, fine inner ring) with the strokes in two weights, mint and white, the green went deeper (#0B6650), and the Company headline became "Our work is our service." (the name means work and service; never explain it as Hebrew) (`logo()` in build.py; favicon, apple-touch-icon and the share image redrawn to match). `MARK` path and `LOGO` in
      build.py; favicon drawn from the same path. Never explain it as Hebrew. Suggest an IP Australia
      trademark search before relying on it.
- [x] PaperSuite (submitted to App Review 2026-10-10, not approved yet, so still "Coming
      soon" with no App Store link): real screens cut from
      `~/Desktop/PaperSuite/docs/screenshots/app-store-1.0/iphone-6.9` into
      `public/img/papersuite/`, real icon (charcoal, gold and red), gold accent, copy now
      notes and PDFs first. When approved: chip -> live, add its App Store link.
- [x] "Real pictures only" (user): no stock photos on any page now. GigPal story uses
      real screens; app pages' og:image is the app icon.
- Lector: no screenshots of the 2026-10-09 update exist; getting them means running
  Lector, which belongs in a Lector session. Current Lector images are real captures.
- [ ] Follow-up: proper 1200x630 link-preview image for home/apps/services/company
      (they still use a stock photo as og:image).
- [x] Checked every page on desktop (1440) and phone (375): no sideways scroll, menu works
- [x] Script check: 16 pages, no broken links, contact form fields unchanged, App Store
      link and demo video present, no stock photos on any page
- [x] Mature pass (user: "like Apple, not vibe coded"): two-tone headlines instead of
      serif italics, no pulsing dot, no coloured glows, no blur, calmer hovers.
- [x] Committed on main as ce8af8b (not pushed) and deployed 2026-10-10, Cloudflare
      version d43a53a7. Live check: 15 pages, 45 linked files, redirects, AASA, auth
      pages, contact endpoint and security headers all fine.
- The GitHub repo is PUBLIC: keep this file and `.claude/` out of commits.
- [ ] Follow-up: home, apps, services, contact, company and 404 still use a stock photo
      as og:image (link previews only). Make one 1200x630 preview image from real screens.
- [ ] Follow-up: when PaperSuite is approved, set `"live": True` in APPS and add its
      App Store button on /papersuite.
- `.claude/launch.json` (untracked) only runs the local preview; it can be deleted.

## How the site is built (what must keep working)

- `build.py` writes every page into `public/` (`python3 build.py`). Deploy is
  `python3 build.py && npx wrangler deploy`: **do not run deploy.**
- `public/assets/site.css` and `public/assets/site.js` are hand-written, not generated.
- `src/worker.js`: redirects for old URLs, security headers, `/api/contact` (Resend),
  Universal Links file, Kilojo/GigPal email auth pages (their own inline styles).
  **Leave the worker alone**: the design change does not need it.
- `src/kilojo-legal.partial.html` feeds the Kilojo privacy/terms pages; uses classes
  `dim`, `small`, `callout`, `label`, `scroll-x`, `stack prose`. Keep those styled in `.prose`.

Must not change:
- URLs: `/`, `/gigpal`, `/kilojo`, `/papersuite`, `/lector`, `/work`, `/studio`, `/contact`,
  `/{app}/privacy`, `/{app}/terms`, `/404.html`, sitemap, robots, favicon path.
- App Store link `https://apps.apple.com/app/id6809133057` (GigPal, the only released app).
- Videos `/gigpal/demo.mp4` (on the page), `/gigpal/review.mp4`, `/kilojo/review.mp4` (App Review).
- Contact form: `form[data-contact]`, fields `name`, `email`, `topic` (select `#topic`, filled
  from `?topic=`), `message`, honeypot `input.hp[name=website]`, `.status`, `button[type=submit]`.
- `site.js` hooks: `.burger` + `.links` (mobile menu), `.reveal` + `.in`, `[data-year]`.
- All legal text stays word for word (only the wrapper design changes).
- Release status per app: GigPal on the App Store; Kilojo, PaperSuite, Lector coming soon.

## What makes the current site look amateur

Gradient text on headlines, glowing colour blobs, orange gradient pill buttons with
glow shadows, stock photos at 22% opacity behind everything, every block in a rounded
card that lifts on hover, a rainbow of coloured icon tiles, "stats" row, Sora font.
That combination is the stock AI-template look.

## Direction (from the references)

- **Apple:** product-led. Each app gets a full-width panel with its name, one line,
  two quiet buttons, and the product itself large. Alternating near-black and
  off-white panels. Centred, confident type; almost no decoration.
- **Awwwards (technology):** editorial type, often a grotesk with an italic serif
  accent ("The *signal* before the search"), lots of space, monochrome with one accent.
- Plan:
  - Type: a neutral grotesk for everything (Inter / Inter Tight, tight tracking at large
    sizes) plus an italic serif accent word (Instrument Serif) instead of gradient text.
  - Colour: near-black `#0B0B0C`, warm off-white `#F5F4F0`, greys, one accent (each app
    keeps its own accent only on its own page). No glows, no gradients on text.
  - Layout: hairline rules instead of boxes, numbered feature lists, big screenshot
    panels, full-bleed photography used at full strength or not at all.
  - Buttons: solid dark / outline, small radius or pill, no shadows.
  - Motion (user asked for premium animations and transitions): headline words rise out
    of a mask on load; scroll reveals fade up with a slight blur clearing, staggered;
    product stages scale in and the phones drift at different speeds on scroll; tiles
    lift their device on hover; cross-page View Transitions (`@view-transition`) so
    moving between pages fades instead of flashing; nav gains its bar after scrolling.
    One easing curve everywhere (`cubic-bezier(.16,1,.3,1)`). All off for reduced motion,
    and content is visible without JavaScript (`html.js` gate).

## Brand rule (user, 2026-10-10)

No Hebrew anywhere, and nothing religious or country-specific about the company itself.
Everything in English. The Company page (`/studio`) was rewritten without the old
"work, service, worship" story. "Australia" stays only in the legal pages (jurisdiction).
The products can still serve churches (Lector, GigPal's worship teams): that is their
market, not the company's identity.

## Positioning (user, 2026-10-10)

Avodahsoft is a **software company**, not "a studio" and not visibly one person. What it
does, in order of emphasis:
1. Builds software for clients (custom apps, idea to App Store).
2. Has its own apps on the App Store (GigPal live; Kilojo, PaperSuite, Lector coming).
3. Sells its apps outright (acquisitions).
4. Trains people in software development (secondary).
Rewrite the copy to be premium and confident. Remove "founder-led", "small on purpose",
"the person who answers your email", "you talk to the builder". No invented claims
(no client logos, team size, numbers that are not true).

New page structure (all old URLs keep working):
- Nav: Apps (`/work`), Services (`/services`, new page), Company (`/studio`), Contact.
- `/services`: build, buy outright, training, plus how a project runs (moved from `/work`).
- Contact topics add "Training" and "Buy an app outright"; drop stale "GigPal early access".

Phones: user says the old frames (silver border + fake notch) look like dummy mock-ups.
Use a realistic iPhone frame: true iPhone proportions, titanium edge, black bezel,
Dynamic Island at Apple's real size and position, side buttons.

## Decisions made

- Light paper site (`#F5F5F2`), dark product "stages" behind the phones (each app's own
  colour: GigPal navy, Kilojo warm charcoal, PaperSuite green-black, Lector black-gold).
- Fonts: Inter (optical sizes) + Instrument Serif italic for one accent word per headline.
- Optional, legal text untouched so far: the GigPal and PaperSuite privacy policies still
  say "an independent software studio based in Australia" in "Who we are".
- Stock photos mostly dropped: several were wrong for their place (a concert photo
  labelled as a dinner table on Kilojo and a desk on PaperSuite; cliché "developer"
  stock). Kept: `mic.jpg` (studio), `singer.jpg` (GigPal story). Files stay in
  `public/img/photos` because og:image tags still point at them.
- Device frames: dark titanium bezel with a thin light edge, not the silver border.
- Home "stats" row was inconsistent ("2 apps in the pipeline" next to four apps): now
  a facts strip saying 1 released, 3 on the way.
- Kilojo's colour on the old site was green, but the app itself is ember orange: the
  new page uses the app's own colour.

## Debug pass (2026-10-10, deployed as 7c2cff8, Cloudflare version 57b817f8)

Done: pill slides on click (JS `.nav-pill`, view transition keeps it steady across
pages), WebP images (6.6 MB -> 0.96 MB; PNGs kept for og:image), faster cross-fade,
batched parallax, wordmark, contrast (--muted #6E6E73), skip link, print CSS,
apple-touch-icon, og image `public/img/og/avodahsoft.png` (rendered with headless
Chrome from `og.html` in the session scratchpad), phone pricing table, Lector stage
on phones, Windows added to every platform list. Live check: 15 pages, 46 files,
redirects, AASA, auth pages, contact endpoint all fine.

## Security pass 1 (Opus, 2026-10-10, deployed as cfbf59f, version bde18305)

Checked and fine: no secrets anywhere in the 43-commit history; TLS 1.2/1.3 only;
DNSSEC on; SPF, Resend DKIM and DMARC (p=quarantine) in place; worker secrets are only
RESEND_API_KEY and KEEPALIVE_TARGETS; auth pages build links from `location` with
textContent/static strings (no XSS seen).
Fixed: http was served unencrypted -> worker 301s to https (localhost excepted);
/api/contact: Workers rate limit CONTACT_LIMIT 5/60s per IP (wrangler.jsonc
`ratelimits`), Origin must be https://avodahsoft.com when present, JSON only, 16 KB
cap, name/topic one line; `.wrangler/cache/wrangler-account.json` untracked.
Tested on `wrangler dev --local-protocol https` and live (403 other origin, 415, 413,
400, 429 after five).

## NEXT WEEK: security audit 2 (user will have Fable; effort xhigh)

- [ ] Content-Security-Policy + COOP for the static pages: move the contact topic
      script into site.js, hash the one-line html.js script, keep 'unsafe-inline'
      for style attributes; test with wrangler dev before deploying. Leave the
      Kilojo/GigPal auth pages alone unless retested end to end.
- [ ] Cloudflare Turnstile on the contact form (needs a widget made in the dashboard).
- [ ] CAA records: only if they list every CA Cloudflare Universal SSL uses, or
      certificate renewal breaks.
- [ ] Cloudflare dashboard: WAF managed rules / Bot Fight Mode, account 2FA, API token
      scopes, "Always Use HTTPS" as belt and braces.
- [ ] Resend: API key used by the worker is sending-only and limited to
      avodahsoft.com (Resend tools: list-api-keys, get-domain).
- [ ] One real contact-form message end to end, with the user's OK (it emails them).
- [ ] HSTS preload: user's decision (hard to undo; covers every subdomain).
- [ ] Kilojo/GigPal Supabase redirect allow-lists (in those projects' sessions).

## Brand colour (user, 2026-10-10): emerald

`--brand:#0E7A55` (text-safe `--brand-ink:#0C6E4C`, on dark `--brand-light:#3FC495`) in
site.css. Used for the logo mark, card numbers, focus rings, selection, favicon,
touch icon and og image. Wordmark ("<b>Avodah</b>soft", bold + light), buttons,
headlines and the nav pill stay black; app pages keep their own accents. Chosen over
cobalt; the user may change it later (one variable). Deployed e858ec6, version 5656075e.
