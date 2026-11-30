# avodahsoft.com design system

The site of a software company that ships its own apps. It should feel like a calm, exact,
Apple-grade product site: the apps are the heroes, the chrome stays quiet. Mode: **Persuade**.
Source of truth for code: `public/assets/site.css`, `public/assets/site.js`, `build.py`.
History and decisions: `REDESIGN.md`.

## Principles

1. **Product first.** Real screens in realistic devices, on dark stages in the app's own colour.
   Never stock photos, never mock-ups that read as fake.
2. **Quiet chrome.** Hairlines, not boxes. No gradient text, no glows, no blur used as decoration.
3. **One voice of motion.** A single easing curve, entrances that settle and then get out of the way.
4. **Nothing depends on JavaScript or motion.** Content is visible without JS (`html.js` gate), and
   every movement has a still version under `prefers-reduced-motion`.

## Colour

| Token | Light | Dark | Use |
|---|---|---|---|
| `--paper` | `#F5F5F2` | `#0B0B0C` | page |
| `--paper-2` | `#ECEBE6` | `#121214` | alternate sections |
| `--card` | `#FFFFFF` | `#17171A` | panels, offers |
| `--ink` | `#111113` | `#F5F5F7` | text, primary buttons |
| `--ink-2` | `#4A4A50` | `#B1B1B8` | body copy |
| `--muted` | `#6E6E73` | `#8A8A90` | captions, second half of headlines |
| `--brand` | `#0B6650` | `#4CC9A6` (as `--brand-light`) | logo, numbers, focus, selection |

Each app page carries its own accent and stage: GigPal `#F47A3A` on navy `#0E1230`, Kilojo
`#F0602F` on `#17110E`, PaperSuite `#F5C324` on `#141416`, Lector `#F4D9A0` (champagne; ink `#8A5314` on light) on `#0A0A0C`,
Inner Room `#D9B36A` on `#0E1730`. Accents never leak onto other pages.

**Theme:** follows the system (`prefers-color-scheme`), with a toggle in the nav that remembers
the visitor's choice (`html[data-theme]`). Stages are dark in both themes.

## Type

Inter (optical sizes) for everything; tight tracking at display sizes (h1 `-.048em`). Headlines are
two-tone: the second clause in `--muted` via `<em>`. Instrument Serif italic is available for a
single accent word, used sparingly.

## Shape and space

Radii `12 / 20 / clamp(22–32px)`; pill buttons, 50 px tall, no shadows. Sections breathe:
`clamp(88px, 11vw, 168px)`. Content width 1240 px plus a `clamp(20px, 4vw, 48px)` gutter.

## Devices

- **iPhone:** Apple's real proportions, titanium band, Dynamic Island, side buttons (`.device`).
- **MacBook:** for desktop apps (Lector). Thin black bezel with notch, aluminium lid edge, the
  base with hinge and thumb scoop, so it reads as a laptop at a glance (`.laptop`).
- **App window:** macOS window chrome (traffic lights, title) for films and secondary screens.
- **iPad:** for stage screens (`.tablet`).
- **Whole or cropped (Samuel, 2026-11-30):** an app page's own stage shows its phones whole, with
  room below them. Only the home stage and the app tiles crop them, rising out of the floor.
  After any change to `site.css` or `site.js`, bump `ASSET_VERSION` in `build.py` (now `20261130b`).

## Motion

- Easing `cubic-bezier(.16,1,.3,1)` everywhere; durations 0.6–1.4 s for entrances, 0.2–0.45 s for
  state changes.
- Headlines rise word by word out of a mask; blocks fade up 24 px, staggered 90 ms.
- Stages scale in, devices rise after them, then drift at different depths on scroll (≥700 px wide).
- The Lector laptop opens its lid on arrival.
- Pinned story: on the home page, "How we work" holds its statement while the four steps advance.
- Tiles lean gently towards the pointer (fine pointers only, max 4°).
- Cross-page transitions fade (`@view-transition`).
- Only `transform` and `opacity` animate. Under reduced motion all of it is off and everything is
  simply shown.
