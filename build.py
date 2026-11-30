#!/usr/bin/env python3
"""Generates the static pages in ./public. Run `python3 build.py`, then `npx wrangler deploy`."""
import json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).parent
PUB = ROOT / "public"
SITE = "https://avodahsoft.com"
# One address everywhere (Samuel, 2026-11-30). hello@ still forwards to the same inbox, for the
# apps already on phones that show it.
SUPPORT = "support@avodahsoft.com"
MAIL = SUPPORT
APPSTORE = "https://apps.apple.com/app/id6809133057"
KILOJO_STORE = "https://apps.apple.com/app/id6808453483"
UPDATED = "2 October 2026"
YEAR = "2026"
ASSET_VERSION = "20261130c"
# Lector ships from the download bucket, not the App Store; the page states the build it links to.
LECTOR_VERSION = "0.3.4"
LECTOR_SIZE = "253 MB"
LECTOR_DMG = f"https://download.avodahsoft.com/lector/Lector-{LECTOR_VERSION}.dmg"

I = {
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M20 6 9 17l-5-5"/></svg>',
    "apple": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.05 12.53c-.02-2.2 1.8-3.26 1.88-3.31-1.02-1.5-2.62-1.7-3.19-1.72-1.36-.14-2.65.8-3.34.8-.69 0-1.75-.78-2.88-.76-1.48.02-2.85.86-3.61 2.18-1.54 2.67-.39 6.62 1.11 8.79.73 1.06 1.6 2.25 2.75 2.21 1.1-.04 1.52-.71 2.85-.71 1.33 0 1.71.71 2.88.69 1.19-.02 1.94-1.08 2.67-2.15.84-1.23 1.19-2.42 1.21-2.48-.03-.01-2.32-.89-2.34-3.54zM14.88 5.6c.61-.74 1.02-1.77.91-2.8-.88.04-1.94.59-2.57 1.33-.56.65-1.05 1.7-.92 2.7.98.08 1.98-.5 2.58-1.23z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "music": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange)"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>',
    "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange)"><path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 12 10 5 10-5"/><path d="m2 17 10 5 10-5"/></svg>',
    "chord": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--purple)"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M8 4v16M13 4v16M3 10h18M3 15h18"/></svg>',
    "gauge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--teal)"><path d="M12 14 16 8"/><path d="M4 20a8 8 0 1 1 16 0"/><circle cx="12" cy="14" r="1.5"/></svg>',
    "speed": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--blue)"><path d="M4 12h4l3-8 4 16 3-8h2"/></svg>',
    "loop": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange-2)"><path d="M17 2l4 4-4 4"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    "lyrics": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--coral)"><path d="M4 6h16M4 12h10M4 18h7"/></svg>',
    "metro": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M9 3h6l3 18H6L9 3Z"/><path d="m12 15 6-9"/></svg>',
    "tuner": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--teal)"><path d="M12 3v18M6 9v6M18 9v6M3 11v2M21 11v2M9 6v12M15 6v12"/></svg>',
    "piano": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--purple)"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M8 4v10M12 4v10M16 4v10"/></svg>',
    "mic": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--coral)"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/></svg>',
    "list": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--blue)"><path d="M8 6h13M8 12h13M8 18h13"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange-2)"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10 21a2 2 0 0 0 4 0"/></svg>',
    "link": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M10 13a5 5 0 0 0 7 0l4-4a5 5 0 0 0-7-7l-1 1"/><path d="M14 11a5 5 0 0 0-7 0l-4 4a5 5 0 0 0 7 7l1-1"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18M8 14h3M13 14h3M8 18h3"/></svg>',
    "leaf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M20 4c-8 0-14 4-15 12 0 2 1 4 3 4 8-1 12-7 12-16Z"/><path d="M5 20c3-5 7-8 12-11"/></svg>',
    "scale": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M12 3v18M5 21h14M6 7h12"/><path d="M6 7 3 13a3 3 0 0 0 6 0L6 7ZM18 7l-3 6a3 3 0 0 0 6 0l-3-6Z"/></svg>',
    "camera": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M3 8a2 2 0 0 1 2-2h2l2-3h6l2 3h2a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8Z"/><circle cx="12" cy="13" r="4"/></svg>',
    "barcode": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" style="color:var(--teal)"><path d="M4 5v14M8 5v14M11 5v14M15 5v14M18 5v14M21 5v14"/></svg>',
    "type": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--purple)"><path d="M4 7V4h16v3M9 20h6M12 4v16"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--green)"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>',
    "build": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange)"><path d="m14.7 6.3 3 3L7 20H4v-3L14.7 6.3Z"/><path d="m16 5 3 3"/></svg>',
    "ship": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--teal)"><path d="M5 18 3 12l9-3 9 3-2 6"/><path d="M12 9V3"/><path d="M2 21c2 0 3-1 5-1s3 1 5 1 3-1 5-1 3 1 5 1"/></svg>',
    "hand": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--purple)"><path d="M12 3v12"/><path d="m8 11 4 4 4-4"/><path d="M4 17v3h16v-3"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="color:var(--orange)"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "learn": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 9l10-5 10 5-10 5L2 9Z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12V4a1 1 0 0 1 1-1h8l9 9-9 9-9-9Z"/><circle cx="8" cy="8" r="1.5"/></svg>',
    "play": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5Z"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2Z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7Z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z"/></svg>',
    "sunrise": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v8M4.9 10.9l1.4 1.4M2 18h2M20 18h2M19.1 10.9l-1.4 1.4M22 22H2"/><path d="m8 6 4-4 4 4"/><path d="M16 18a4 4 0 0 0-8 0"/></svg>',
    "headphones": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20M2 12h20"/></svg>',
    "timer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 2h4M12 14l3-3"/><circle cx="12" cy="14" r="8"/></svg>',
    "voice": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 11 18-5v12L3 14v-3Z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/></svg>',
    "podcast": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="11" r="1"/><path d="M11 17a1 1 0 0 1 2 0c0 .5-.34 3-.5 4.5a.5.5 0 0 1-1 0c-.16-1.5-.5-4-.5-4.5Z"/><path d="M8 14a5 5 0 1 1 8 0"/><path d="M17 18.5a9 9 0 1 0-10 0"/></svg>',
}
# Icons take the colour of the text around them and are hidden from screen readers.
I = {k: re.sub(r' style="[^"]*"', "", v).replace("<svg ", '<svg aria-hidden="true" ', 1) for k, v in I.items()}
ARR = I["arrow"].replace("<svg ", '<svg class="arr" ', 1)
# The company mark: two strokes, one open and one sweeping round to the left.
MARK = "M12 9 24 29M36 9v12c0 11-8 18-23 19"
# The mark (2026-10-14): two strokes, joined, in a seal. The name means both work and service, and
# the mark is two strokes in two weights (mint and white, as the wordmark is Avodah bold and soft
# light) joined into one letter; the seal is a maker's mark, the stamp a craftsman strikes on work
# they stand behind. Never explain it on the site. Drawn once here; the favicon, the home-screen
# icon and the share image are made from the same shapes.
SEAL_RING = 20.6
MARK_AT = "translate(9.6 9.2) scale(.6)"
MARK_A, MARK_B = "M12 9 24 29", "M36 9v12c0 11-8 18-23 19"
MINT, LEAF_TOP, LEAF_BOTTOM = "#A3E6CF", "#12805F", "#08503F"


def logo(uid):
    """The mark as inline SVG. `uid` keeps each copy's gradient id apart on a page."""
    stroke = f'transform="{MARK_AT}" fill="none" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<svg viewBox="0 0 48 48" aria-hidden="true"><defs><linearGradient id="lf-{uid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{LEAF_TOP}"/><stop offset="1" stop-color="{LEAF_BOTTOM}"/></linearGradient></defs>'
            f'<circle cx="24" cy="24" r="24" fill="url(#lf-{uid})"/><circle cx="24" cy="24" r="{SEAL_RING}" fill="none" stroke="#fff" stroke-opacity=".32" stroke-width="1.3"/><path d="{MARK_A}" {stroke} stroke="{MINT}"/><path d="{MARK_B}" {stroke} stroke="#fff"/></svg>')


LOGO = logo("nav")

NAV = [("/work", "Apps"), ("/services", "Services"), ("/studio", "Company"), ("/contact", "Contact")]

APPS = {
    "gigpal": {"name": "GigPal", "href": "/gigpal", "icon": "/img/gigpal/icon.png", "store_id": 6809133057, "live": True, "dark": True,
               "tagline": "The practice room in your pocket.", "shot": ("/img/gigpal/chords.png", "GigPal following the chords of a song")},
    "kilojo": {"name": "Kilojo", "href": "/kilojo", "icon": "/img/kilojo/icon.png", "store_id": 6808453483, "live": True, "dark": False,
               "tagline": "A food diary that reads your plate.", "shot": ("/img/kilojo/2-snap-your-meal.png", "Kilojo photographing a meal")},
    "papersuite": {"name": "PaperSuite", "href": "/papersuite", "icon": "/img/papersuite/icon.png", "store_id": 6819472566, "soon": "is coming to iPhone and iPad", "live": False, "dark": False,
                   "tagline": "Every document, in one place.", "shot": ("/img/papersuite/03-notes.png", "PaperSuite notes: due today, pinned and today&rsquo;s reminders")},
    "lector": {"name": "Lector", "href": "/lector", "icon": "/img/lector/icon.png", "live": True, "where": "download", "dark": True,
               "tagline": "The church presenter that listens.", "screen": ("/img/lector/projector.png", "Romans 8:28 on the projector in Lector&rsquo;s Gold Leaf theme")},
    "innerroom": {"name": "Inner Room", "href": "/innerroom", "icon": "/img/innerroom/icon.png", "store_id": 6826084303, "soon": "is coming to iPhone and Android", "live": False, "dark": True,
                    "tagline": "A quiet place to read, pray and listen.",
                    "shot": ("/img/innerroom/02-prayer.png", "Inner Room Build: prayer points, declarations, fasting, answered prayers and meditation")},
    # Australia only. Add "store_id" (the App Store Connect app id) and the page follows the store on its own.
    "goldbill": {"name": "Goldbill", "href": "/goldbill", "icon": "/img/goldbill/icon.png", "soon": "is coming to iPhone in Australia", "live": False, "dark": True,
                 "tagline": "Invoices and quotes, between jobs.", "shot": ("/img/goldbill/01-home.png", "Goldbill Home: what is owed to you, what is overdue and what is due this week")},
}


# Before first paint: mark the page as scripted and apply the remembered or system appearance,
# so a dark page never flashes light.
THEME_JS = "<script>(function(){var d=document.documentElement,t;d.classList.add('js');try{t=localStorage.getItem('theme')}catch(e){}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';d.setAttribute('data-theme',t);var m=document.querySelector('meta[name=theme-color]');if(m)m.content=t==='dark'?'#0B0B0C':'#F5F5F2'})()</script>"

# Which apps are on the App Store is asked of Apple at every build, so the badges, buttons and counts
# follow the store on their own. The last answer is kept in appstore.json for a build with no internet.
DEVELOPER_ID = 6806029749
STORE_CACHE = ROOT / "appstore.json"


def store_apps():
    try:
        url = f"https://itunes.apple.com/lookup?id={DEVELOPER_ID}&entity=software&country=au&limit=200"
        with urllib.request.urlopen(url, timeout=10) as r:
            found = sorted(x["trackId"] for x in json.load(r)["results"] if x.get("wrapperType") == "software")
        if found:
            STORE_CACHE.write_text(json.dumps(found) + "\n")
            return found
    except Exception as e:
        print("App Store lookup failed, using appstore.json:", e)
    return json.loads(STORE_CACHE.read_text()) if STORE_CACHE.is_file() else [a["store_id"] for a in APPS.values() if a.get("live") and "store_id" in a]


STORE_IDS = store_apps()
for _a in APPS.values():
    if "store_id" in _a:
        _a["live"] = _a["store_id"] in STORE_IDS
        _a["store"] = f"https://apps.apple.com/app/id{_a['store_id']}"


def listing(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


ON_STORE = [a["name"] for a in APPS.values() if a["live"] and a.get("where", "store") == "store"]
AVAILABLE = [a["name"] for a in APPS.values() if a["live"]]
SOON = [a for a in APPS.values() if not a["live"]]
PLATFORMS = ["iPhone", "iPad", "Android", "Mac", "Windows", "the web"]
# "GigPal, Kilojo and PaperSuite are on the App Store, Lector is a free download for Mac, and Inner Room is coming to iPhone and Android."
APPS_NOW = listing([f'{listing(ON_STORE)} {"is" if len(ON_STORE) == 1 else "are"} on the App Store']
                   + [f'{a["name"]} is a free download for Mac' for a in APPS.values() if a["live"] and a.get("where") == "download"]
                   + [f'{a["name"]} {a["soon"]}' for a in SOON])


def head(title, desc, path, image, theme="", extra=""):
    full = title if "Avodahsoft" in title else f"{title} · Avodahsoft"
    ld = json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "Avodahsoft", "url": SITE, "email": MAIL, "logo": f"{SITE}/favicon.svg",
                     "description": "Avodahsoft designs and builds software for iPhone, iPad, Android, Mac, Windows and the web: custom development for clients, its own apps on the App Store, app acquisitions and training."})
    body = f' class="{theme}"' if theme else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{full}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F5F5F2">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.svg?v={ASSET_VERSION}" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={ASSET_VERSION}">
<meta property="og:site_name" content="Avodahsoft">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
{THEME_JS}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400..700&display=swap">{extra}
<link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSION}">
<script type="application/ld+json">{ld}</script>
</head>
<body{body}>
<a class="skip" href="#main">Skip to content</a>'''


def nav(current):
    items = []
    for i, (href, label) in enumerate(NAV):
        cur = ' aria-current="page"' if current == href else ""
        items.append(f'<a href="{href}"{cur} style="--i:{i}">{label}</a>')
    return f'''
<header class="nav">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Avodahsoft home">{LOGO}<span class="wm"><b>Avodah</b>soft</span></a>
    <nav class="links" id="site-menu" aria-label="Primary"><span class="nav-pill" aria-hidden="true"></span>{"".join(items)}</nav>
    <button class="theme" type="button" aria-label="Dark appearance" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><mask id="theme-cut"><rect x="-4" y="-4" width="32" height="32" fill="#fff"/><circle class="cut" cx="16.5" cy="7.5" r="6.5" fill="#000"/></mask><circle class="core" cx="12" cy="12" r="8" fill="currentColor" mask="url(#theme-cut)"/><path class="rays" d="M12 1.5v2.2M12 20.3v2.2M4.6 4.6l1.5 1.5M17.9 17.9l1.5 1.5M1.5 12h2.2M20.3 12h2.2M4.6 19.4l1.5-1.5M17.9 6.1l1.5-1.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
    <button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-menu"><span></span><span></span></button>
  </div>
</header>
<main id="main">'''


FOOT = f'''</main>
<footer class="foot dark">
  <div class="wrap">
    <div class="cols">
      <div class="about">
        <a class="brand" href="/" aria-label="Avodahsoft home">{logo("foot")}<span class="wm"><b>Avodah</b>soft</span></a>
        <p>Avodahsoft designs and builds software for iPhone, iPad, Android, Mac, Windows and the web, for clients and under its own name.</p>
        <a class="mail" href="mailto:{MAIL}">{MAIL}</a>
      </div>
      <div><h4>Apps</h4><a href="/gigpal">GigPal</a><a href="/kilojo">Kilojo</a><a href="/papersuite">PaperSuite</a><a href="/lector">Lector</a><a href="/innerroom">Inner Room</a><a href="/goldbill">Goldbill</a><a href="/work">All apps</a></div>
      <div><h4>Company</h4><a href="/services">Services</a><a href="/studio">About</a><a href="/contact">Contact</a><a href="/contact?topic=Support">Support</a></div>
      <div><h4>Legal</h4><a href="/gigpal/privacy">GigPal privacy</a><a href="/gigpal/terms">GigPal terms</a><a href="/kilojo/privacy">Kilojo privacy</a><a href="/kilojo/terms">Kilojo terms</a><a href="/papersuite/privacy">PaperSuite privacy</a><a href="/papersuite/terms">PaperSuite terms</a><a href="/lector/privacy">Lector privacy</a><a href="/innerroom/privacy">Inner Room privacy</a><a href="/innerroom/terms">Inner Room terms</a><a href="/goldbill/privacy">Goldbill privacy</a><a href="/goldbill/terms">Goldbill terms</a></div>
    </div>
    <div class="legal"><span>&copy; <span data-year>{YEAR}</span> Avodahsoft. All rights reserved.</span><span>Apple, the App Store, iPhone, iPad and Mac are trademarks of Apple Inc. Windows is a trademark of Microsoft Corporation. Android and Google Play are trademarks of Google LLC.</span></div>
  </div>
</footer>
<script src="/assets/site.js?v={ASSET_VERSION}" defer></script>
</body>
</html>
'''


def write(rel, content):
    out = PUB / rel.lstrip("/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


def use_webp(html):
    """Points each <img> at the WebP copy of its picture when there is one; link previews keep the PNG."""
    def swap(m):
        return f'{m.group(1)}{m.group(2)}.webp"' if (PUB / (m.group(2).lstrip("/") + ".webp")).is_file() else m.group(0)
    return re.sub(r'(<img [^>]*?src=")(/img/[^"]+)\.png"', swap, html)


def page(path, title, desc, body, current=None, image="/img/og/avodahsoft-seal.png", out=None, theme="", extra=""):
    write(out or (path + ".html" if path != "/" else "/index.html"), use_webp(head(title, desc, path, image, theme, extra) + nav(current) + body + FOOT))


# ---------------------------------------------------------------- building blocks
def chip(live, where="store"):
    if not live:
        return '<span class="chip"><i></i>Coming soon</span>'
    return '<span class="chip live"><i></i>Free for Mac</span>' if where == "download" else '<span class="chip live"><i></i>On the App Store</span>'


def more(label, href=None):
    inner = f"<span>{label}</span>{ARR}"
    return f'<a class="more" href="{href}">{inner}</a>' if href else f'<span class="more">{inner}</span>'


def phone(src, alt="", eager=False, d=None, first=False):
    style = f' style="--d:{d}"' if d is not None else ""
    priority = ' fetchpriority="high"' if first else ""
    return (f'<div class="device"{style}><div class="screen"><img src="{src}" alt="{alt}" width="640" height="1387" '
            f'loading="{"eager" if eager else "lazy"}"{priority} decoding="async"></div></div>')


def mac(src, alt="", eager=False, d=None):
    """A desktop app's screen in a MacBook: the lid with its notch, then the base."""
    style = f' style="--d:{d}"' if d is not None else ""
    return (f'<div class="laptop"{style}><div class="lid"><div class="glass"><img src="{src}" alt="{alt}" width="1600" height="1000" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"></div></div><div class="base"></div></div>')



def phones(left, centre, right):
    """Three phones on a stage: the middle one first and largest, the outer two drifting faster."""
    return ('<div class="phones">'
            f'<div class="plx side" data-depth="64">{phone(*left, eager=True, d=1)}</div>'
            f'<div class="plx" data-depth="22">{phone(*centre, eager=True, d=0, first=True)}</div>'
            f'<div class="plx side" data-depth="64">{phone(*right, eager=True, d=2)}</div>'
            '</div>')


def macs(main, front=None):
    """The main window on a stage; `front` floats a second screen over its corner when it adds something."""
    float_html = f'<div class="float"><div class="plx" data-depth="70">{mac(*front, eager=True, d=1)}</div></div>' if front else ""
    return f'<div class="displays"><div class="plx" data-depth="18">{mac(*main, eager=True, d=0)}</div>{float_html}</div>'


def stage(media, app=None, theme=""):
    bar = ""
    if app:
        a = APPS[app]
        bar = (f'<div class="stage-bar"><span class="who"><img src="{a["icon"]}" alt="" width="30" height="30">{a["name"]}{chip(a["live"], a.get("where", "store"))}</span>'
               f'{more("Explore " + a["name"], a["href"])}</div>')
    return f'<div class="stage reveal{" " + theme if theme else ""}">{bar}{media}</div>'


def verse(text, ref, cls):
    return f'<figure class="{cls}"><blockquote><p>{text}</p></blockquote><figcaption>{ref}</figcaption></figure>'


def tile(key, desc, wide=False):
    """An app's tile; `wide` spans the row, for an app that ends a row on its own."""
    a = APPS[key]
    if "verse" in a:
        media = verse(*a["verse"], "tile-verse")
    else:
        media = mac(*a["screen"]) if "screen" in a else phone(*a["shot"])
    return f'''<a class="tile t-{key}{" dark" if a["dark"] else ""}{" wide" if wide else ""} reveal" href="{a["href"]}">
        <div class="tile-top"><img src="{a["icon"]}" alt="" width="48" height="48" loading="lazy">{chip(a["live"], a.get("where", "store"))}</div>
        <h3>{a["name"]}</h3>
        <p class="tagline">{a["tagline"]}</p>
        <p class="desc">{desc}</p>
        {more("Explore " + a["name"])}
        <div class="tile-media">{media}</div>
      </a>'''


def section_head(kicker, title, lead=None):
    lead_html = f'<p class="lead reveal">{lead}</p>' if lead else ""
    return f'<div class="section-head{"" if lead else " solo"}"><div><p class="kicker reveal">{kicker}</p><h2 class="words">{title}</h2></div>{lead_html}</div>'


def feature(icon, title, text, img=None):
    """A feature tile; with `img` (src, alt) it shows the thing itself above the words, as a product page should."""
    pic = f'<img src="{img[0]}" alt="{img[1]}" width="1200" height="750" loading="lazy" decoding="async">' if img else ""
    return f'<div class="feature{" pic" if img else ""} reveal">{pic}{I[icon]}<h3>{title}</h3><p>{text}</p></div>'


def features(*items, cls=""):
    return f'<div class="features{" " + cls if cls else ""}" data-stagger>' + "".join(feature(*f) for f in items) + "</div>"


def check_list(items):
    return '<ul class="checks">' + "".join(f"<li>{I['check']}<span>{t}</span></li>" for t in items) + "</ul>"


def facts(*items):
    return '<div class="facts" data-stagger>' + "".join(f'<div class="reveal"><b>{n}</b><span>{t}</span></div>' for n, t in items) + "</div>"


def steps(*items):
    return '<div class="steps" data-stagger>' + "".join(f'<div class="step reveal"><span class="n"></span><h3>{t}</h3><p>{p}</p></div>' for t, p in items) + "</div>"


def app_hero(key, title, lead, actions, chips=()):
    a = APPS[key]
    extra = "".join(f'<span class="chip">{c}</span>' for c in chips)
    return f'''
<section class="hero">
  <div class="wrap">
    <div class="app-id reveal"><img src="{a["icon"]}" alt="{a["name"]} app icon" width="60" height="60"><div><p class="name">{a["name"]}</p><div class="chips">{chip(a["live"], a.get("where", "store"))}{extra}</div></div></div>
    <h1 class="display words">{title}</h1>
    <div class="hero-row">
      <p class="lead reveal" style="--i:2">{lead}</p>
      <div class="actions reveal" style="--i:3">{actions}</div>
    </div>
  </div>
</section>'''


def story(kicker, title, body, media):
    return f'''
<section class="section alt story">
  <div class="wrap split">
    <div><p class="kicker reveal">{kicker}</p><h2 class="words">{title}</h2><div class="copy reveal">{body}</div></div>
    <div class="reveal">{media}</div>
  </div>
</section>'''


def trust(title, body, actions, kicker="Privacy", flush=True):
    """`flush=False` after an alternate (tinted) section, so the panel keeps the section's space above it."""
    return f'''
<section class="section{" flush-top" if flush else ""}">
  <div class="wrap">
    <div class="panel trust reveal">
      <div><p class="kicker">{kicker}</p><h2>{title}</h2></div>
      <div class="body">{body}<div class="actions">{actions}</div></div>
    </div>
  </div>
</section>'''


def closing(kicker, title, lead, actions):
    return f'''
<section class="closing dark">
  <div class="wrap">
    <p class="kicker reveal">{kicker}</p>
    <h2 class="words">{title}</h2>
    <p class="lead reveal">{lead}</p>
    <div class="actions reveal">{actions}</div>
  </div>
</section>'''


def offers(cls=""):
    """What Avodahsoft does: client work, its own products and acquisitions first, then training."""
    return f'''<div class="offers{" " + cls if cls else ""}" data-stagger>
      <a class="offer reveal" href="/services#build"><span class="n">01</span><div><h3>Custom software development</h3><p>We design and engineer apps for iPhone, iPad, Android, Mac, Windows and the web: product strategy, interface design, engineering, backend services and App Store release. Every engagement has a written scope, a fixed price and a working build every week.</p>{more("Start a project")}</div></a>
      <a class="offer reveal" href="/work"><span class="n">02</span><div><h3>Our products</h3><p>We publish our own apps on the App Store. {listing(AVAILABLE)} are available now{", and " + listing(a["name"] for a in SOON) + (" is" if len(SOON) == 1 else " are") + " on the way" if SOON else ""}. Each is designed, built and supported in-house, to the same standard as our client work.</p>{more("View our apps")}</div></a>
      <a class="offer reveal" href="/services#acquire"><span class="n">03</span><div><h3>App acquisitions</h3><p>Our apps are available to acquire, in whole or in part. Each sale includes the codebase, documentation, store listings and revenue history where it exists, with a managed transition for existing users.</p>{more("Enquire about acquisitions")}</div></a>
    </div>
    <a class="learn reveal" href="/services#training"><span class="n">04</span><div><h3>Training</h3><p>Practical training in app development for individuals and teams, taught from production apps: design, engineering and App Store release.</p></div>{more("Ask about training")}</a>'''


# ---------------------------------------------------------------- home
HOME = f'''
<section class="hero">
  <div class="wrap">
    <p class="kicker reveal">Our work is our service.</p>
    <h1 class="display words">We design, build and ship software.</h1>
    <div class="hero-row">
      <p class="lead reveal" style="--i:2">Avodahsoft is a software company working across iPhone, iPad, Android, Mac, Windows and the web. We build products for clients, publish our own apps on the App Store, and offer them for acquisition.</p>
      <div class="actions reveal" style="--i:3"><a class="btn btn-dark" href="/contact?topic=New%20project">Start a project {ARR}</a><a class="btn btn-line" href="/work">View our apps</a></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    {stage(phones(("/img/gigpal/library.png", "GigPal library screen"), ("/img/gigpal/chords.png", "GigPal chord view following a song"), ("/img/gigpal/mixer.png", "GigPal stem mixer with vocals, piano, bass, drums and other")), app="gigpal", theme="t-gigpal")}
    {facts((str(len(STORE_IDS)), "apps available on the App Store" if len(STORE_IDS) != 1 else "app available on the App Store"), (str(len(APPS)), "products designed and built in-house"), (str(len(PLATFORMS)), "platforms: " + listing(PLATFORMS)), ("End to end", "from first design to App Store release"))}
  </div>
</section>

<section class="section">
  <div class="wrap">
    {section_head("Services", "Product development, <em>end to end.</em>", "We take software from first design to App Store release, for our clients and for ourselves, and the apps we build are available to acquire.")}
    {offers()}
  </div>
</section>

<section class="section flush-top">
  <div class="wrap">
    {section_head("Products", "Our apps. <em>Designed and built in-house.</em>", APPS_NOW + ".")}
    <div class="tiles" data-stagger>
      {tile("gigpal", "Split any song into vocals, piano, bass, drums and more, follow the chords as they play, change key and tempo, and rehearse with a metronome, tuner and recorder.")}
      {tile("kilojo", "Photograph a meal for calories and macros, scan a barcode for the manufacturer&rsquo;s figures, or enter it by hand. Every number stays editable.")}
      {tile("papersuite", "Notes, scanning, PDF filling and signing, conversion and merging, answers drawn from your own notes, and habits, in one app.")}
      {tile("lector", "Church presentation for Mac that hears the scripture being preached and has the verse on the screens in one tap, then runs the lyrics, slides, videos, stage display and stream. Free.")}
      {tile("innerroom", "A free Christian devotional app for iPhone and Android. Four Bibles that work offline, the original Hebrew and Greek, notes, prayer, fasting and sermons, kept on your phone and in your own backups.", wide=True)}
      {tile("goldbill", "Australian tax invoices and quotes on iPhone: GST and your ABN worked out, PayID and bank details on every PDF, and who still owes you on Home. No account, and it works with no signal.", wide=True)}
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="pin">
    <div class="pin-head">
    <p class="kicker reveal">How we work</p>
    <p class="statement words">A written scope. A working build every week. <em>Everything handed over at the end.</em></p>
    <p class="lead reveal statement-lead">Every engagement follows the same process, whether the product is ours or yours.</p>
    </div>
    <div class="pin-steps"><span class="pin-rail" aria-hidden="true"></span>
    {features(
        ("mail", "Direct access", "You deal directly with engineering, without account managers or intermediaries, so decisions are quick and nothing is lost in translation."),
        ("build", "Fixed scope and price", "Screens, states and exclusions are agreed in writing before work begins. The price changes only if the scope does, and only with your approval."),
        ("ship", "Weekly builds", "A working build on your own device every week, so feedback arrives while changes are still inexpensive."),
        ("hand", "Full ownership", "You own the code, accounts and signing keys, with documentation thorough enough for any developer to continue the work."),
        cls="four")}
    <p class="reveal">{more("Our process", "/services")}</p>
    </div>
    </div>
  </div>
</section>
{closing("Contact", "Have a project in mind? <em>Let&rsquo;s talk.</em>", "New products, acquisitions, training or support. Every enquiry receives a considered reply, usually within one business day.", f'<a class="btn btn-dark" href="/contact">Get in touch {ARR}</a><a class="btn btn-line" href="mailto:{MAIL}">{MAIL}</a>')}
'''
page("/", "Avodahsoft · Software for iPhone, iPad, Android, Mac, Windows and the web", "Avodahsoft is a software company. We design and build apps for clients, publish our own on the App Store (GigPal, Kilojo, PaperSuite, Lector, Inner Room and Goldbill), and offer them for acquisition.", HOME)

# ---------------------------------------------------------------- gigpal
GIGPAL = f'''{app_hero("gigpal", "Practice like the band is in the room.",
    "GigPal turns any song into a rehearsal. Pull the vocals, piano, bass and drums apart, follow the chords as they change, slow it down, move the key, loop the hard bit, and record yourself over the top.",
    f'<a class="btn btn-dark btn-store" href="{APPSTORE}">{I["apple"]} Download on the App Store</a><a class="btn btn-line" href="#features">See what it does</a>', ["iPhone"])}

<section>
  <div class="wrap">
    {stage(phones(("/img/gigpal/library.png", "GigPal library with demo songs, keys and tempos"), ("/img/gigpal/chords.png", "GigPal chords following the song"), ("/img/gigpal/mixer.png", "GigPal stem mixer with vocals, piano, bass, drums and other")))}
    {facts(("5", "stems per song"), ("3", "chord notations"), ("&plusmn;12", "semitones of key change"), ("0", "ads or trackers"))}
  </div>
</section>

<section class="section dark on-stage" id="film" style="margin-top:clamp(88px,11vw,168px)">
  <div class="wrap">
    <div class="film">
      <div><p class="kicker reveal">See it in action</p><h2 class="words">GigPal <em>in three minutes.</em></h2><p class="lead reveal">Signing in, adding a song, separating the stems, following the chords and building a setlist.</p></div>
      <div class="device film-device reveal"><div class="screen"><video controls playsinline preload="metadata" poster="/img/gigpal/review-poster.jpg"><source src="/gigpal/demo.mp4" type="video/mp4">Your browser cannot play this video. <a href="/gigpal/demo.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play the GigPal demo" hidden>{I["play"]}</button></div></div>
    </div>
    <ul class="gallery" data-stagger>
      <li class="reveal">{phone("/img/gigpal/mixer.png", "GigPal stem mixer with vocals, piano, bass, drums and other")}<p class="cap">Stem mixer</p></li>
      <li class="reveal">{phone("/img/gigpal/chords.png", "GigPal chords following the song")}<p class="cap">Chords</p></li>
      <li class="reveal">{phone("/img/gigpal/metronome.png", "GigPal metronome")}<p class="cap">Metronome</p></li>
      <li class="reveal">{phone("/img/gigpal/setlists.png", "GigPal setlists")}<p class="cap">Setlists</p></li>
    </ul>
  </div>
</section>

<section class="section" id="features">
  <div class="wrap">
    {section_head("Features", "One app. <em>The whole practice room.</em>", "Built for gigging musicians, worship teams, choirs, students and anyone who learns songs by ear.")}
    {features(
        ("layers", "Stem mixer", "Separate a song into vocals, piano and keys, bass, drums and everything else. Solo the part you are learning or mute the part you play."),
        ("chord", "Chords that follow the song", "The chord progression is detected on your device and highlighted bar by bar as the song plays. Read it as letters, as numbers (1, 4, 5, 7&flat;) or as solfa."),
        ("gauge", "Key and tempo", "Every song is analysed for key, tempo and beats the moment you add it. Re-analyse in a tap if you disagree, and see it laid out on a piano."),
        ("speed", "Speed and pitch", "Slow a passage to half speed without changing the pitch, or move the whole song into your singing key. Both stay locked to the chords and lyrics."),
        ("loop", "Sections and loops", "GigPal finds the intro, verses and choruses. Tap a section to jump to it or loop it until it is under your fingers."),
        ("lyrics", "Lyrics finder", "Pull in synced lyrics for the song you are working on and follow them as they scroll. Save any lyrics you find, or paste ones you read elsewhere, and edit them later."),
        ("metro", "Metronome", "A rock-solid metronome with tap tempo, count-in, accents and subdivisions, designed to be heard over a full band."),
        ("tuner", "Tuner", "A chromatic tuner with a clear needle and cents readout, accurate to the cent on guitar and bass, low strings included. Works for voice, brass and strings too."),
        ("piano", "Piano and chord keys", "A sampled grand piano on iPhone and iPad. One key plays a whole chord in your key, with pads 1&ndash;8, passing chords and a soft synth pad underneath. Turn the phone sideways for a full keyboard, and solo over chords in two rows."),
        ("mic", "Recorder", "Record yourself over the mix or on its own. Every take is analysed for key and tempo too, so you can see how the rehearsal went."),
        ("list", "Setlists", "Group songs into setlists for a gig or a service, give each set a date and each song a note, reorder by drag, and Play set runs through them in order."),
        ("link", "Play Along", "Paste a YouTube, Spotify, Apple Music or SoundCloud link and play along with the tuner, metronome and piano on top. Every link you play is kept, ready to name."))}
  </div>
</section>
{story("Why GigPal", "Every practice tool. <em>One app.</em>",
    "<p>Musicians usually rehearse with a chord app, a metronome, a tuner and the song open in a browser tab. GigPal brings them together on one screen, keeps them in sync, and stays out of the way while you play.</p>",
    f'<div class="devices">{phone("/img/gigpal/tools.png", "GigPal tools: tuner, metronome, piano, chord finder and more")}{phone("/img/gigpal/tuner.png", "GigPal chromatic tuner")}</div>')}

<section class="section">
  <div class="wrap">
    {section_head("How it works", "From file to rehearsal <em>in a minute.</em>")}
    {steps(
        ("Add a song", "From your files, your camera roll, a link, or a fresh recording. Demo songs are included so you can try everything first."),
        ("Analysed on your phone", "Key, tempo, beats, chords and sections are detected on the device itself. Nothing leaves your phone for this step."),
        ("Separate the stems", "The song is separated in the cloud using the same open-source model family the big apps rely on, then deleted from our servers."),
        ("Practise", "Mix the parts, follow the chords, slow it down, loop it, record yourself. Then add it to the setlist for Sunday."))}
  </div>
</section>

<section class="section flush-top">
  <div class="wrap split top">
    <div><p class="kicker reveal">Pricing</p><h2 class="words" style="margin-top:20px">GigPal is free. <em>Stems included.</em></h2><p class="lead reveal" style="margin-top:24px">Everything that runs on your phone is free. Cloud stem separation costs real computing time, so version 1.0 includes it with a fair-use limit of three songs a day per account. A GigPal Pro plan with a higher allowance is planned for a later update and will be billed through the App Store.</p></div>
    <div class="panel reveal">
      <table class="compare">
        <tr><th>Feature</th><th>Free</th><th>Pro (planned)</th></tr>
        <tr><td>Library, key, tempo, chords, sections</td><td class="yes">&check;</td><td class="yes">&check;</td></tr>
        <tr><td>Speed and pitch, loops, lyrics</td><td class="yes">&check;</td><td class="yes">&check;</td></tr>
        <tr><td>Metronome, tuner, piano and chord keys, solfa, recorder, Play Along</td><td class="yes">&check;</td><td class="yes">&check;</td></tr>
        <tr><td>Setlists, saved lyrics, sync across devices</td><td class="yes">&check;</td><td class="yes">&check;</td></tr>
        <tr><td>Stem separation (vocals, piano, bass, drums, other)</td><td class="yes">3 a day</td><td class="yes">More</td></tr>
      </table>
    </div>
  </div>
</section>
{trust("Private by design. <em>Your music stays yours.</em>",
    "<p>No advertising, no analytics SDKs, no tracking. Analysis runs on your device. Songs you separate are uploaded over an encrypted connection, processed, returned to you and deleted from our servers. You can delete your account and everything with it from inside the app.</p>",
    '<a class="btn btn-line" href="/gigpal/privacy">Privacy policy</a><a class="btn btn-line" href="/gigpal/terms">Terms of use</a>')}
'''
page("/gigpal", "GigPal · Practice like the band is in the room", "GigPal is a music practice app for iPhone, iPad and the web: stem separation, chords that follow the song, key and tempo control, metronome, tuner, piano, recorder and setlists.", GIGPAL, current="/work", image="/img/gigpal/icon.png", theme="t-gigpal")

# ---------------------------------------------------------------- lector
DOWNLOAD = f'<a class="btn btn-dark" href="{LECTOR_DMG}">Download for Mac {ARR}</a>'
# Windows has a place beside the Mac download, marked as coming, so nobody hunts for it.
WINDOWS_SOON = '<span class="btn btn-line btn-soon" aria-disabled="true">Windows <small>Coming soon</small></span>'
LECTOR = f'''{app_hero("lector", "The church presenter that listens.",
    "Lector runs the whole service &mdash; lyrics, slides, videos, the stage screen and the stream &mdash; and hears the scripture being preached. &ldquo;Turn with me to Romans eight twenty-eight&rdquo; and the verse is ready, in one tap or on its own. Recognition runs on the Mac; nothing said leaves the room.",
    f'{DOWNLOAD}{WINDOWS_SOON}<a class="more" href="#films"><span>See it work</span>{ARR}</a>', ["Mac with Apple silicon", "Windows coming soon"])}

<section>
  <div class="wrap">
    {stage(macs(("/img/lector/hero.png", "Lector&rsquo;s operator window on a Sunday: the service down the left, the verses heard in the centre, the projector preview and the transcript on the right")))}
  </div>
</section>

<section class="section">
  <div class="wrap">
    {facts(("4", "Bibles on the computer, with no internet at all"), ("8", "screens from one service: projector, choir, lobby, stream"), ("1", "tap from the verse heard to the screens"), ("0", "accounts, logins or tracking"))}
  </div>
</section>

<section class="section" id="features">
  <div class="wrap">
    {section_head("For the media desk", "Built for a volunteer <em>on a Sunday morning.</em>")}
    {features(
        ("mic", "Hears the reference", "&ldquo;Turn with me to Romans eight twenty-eight&rdquo; and the verse is queued before the page is found. A sure reference goes straight to the screens if you ask; the rest wait for one key. In the King James, or the translation named out loud.", ("/img/lector/f-listen.png", "Two verses heard, each a card with the verse, how sure Lector is, Add and Live")),
        ("lyrics", "Follows the reading", "Once a passage is up, the verse being read lights up, the others fade, and the page turns itself. Cautious on purpose: it waits rather than jumps.", ("/img/lector/f-follow.png", "Psalm 23 on the screen with the verse being read lit")),
        ("type", "Catches a quote", "&ldquo;I can do all things through Christ&hellip;&rdquo; with no chapter and verse still finds Philippians 4:13 &mdash; in the King James&rsquo; words or a modern Bible&rsquo;s, a word misheard, or split by a breath.", ("/img/lector/f-quotes.png", "Philippians 4:13 found from its words, with the words heard under it")),
        ("layers", "Up to eight screens", "The projector, the choir&rsquo;s monitor, the lobby and the stream each take a look &mdash; a theme, a text size, which layers to show &mdash; and every screen sees the same service. The stream goes into OBS as a browser source.", ("/img/lector/f-screens.png", "A screen in Settings: its display, look, theme and layout")),
        ("music", "Lyrics, slides and video", "Lyrics pasted once and arranged by part, PowerPoint, Keynote and PDF decks, slides made in Lector, videos and pictures behind the words, walk-in music, and a loop of announcements for the foyer. The stage screen and a phone remote come along.", ("/img/lector/f-songs.png", "A hymn in the centre, its slides in parts")),
        ("calendar", "Plans ahead", "Save an order of service under a name and a day, or drag one onto a calendar. On the morning, the Service column offers it: open, and the whole Sunday is waiting.", ("/img/lector/f-plan.png", "The calendar with three services planned")))}
  </div>
</section>

<section class="section alt" id="films">
  <div class="wrap">
    {section_head("See it work", "A Sunday, <em>in four short films.</em>", "Recorded from the app as it runs. The sermon is spoken, the verses are heard, and nothing is staged after the fact.")}
    <ul class="films" data-stagger>
      <li class="reveal"><div class="window film-device"><div class="bar" aria-hidden="true"><i></i><i></i><i></i><span>Lector</span></div><div class="pane"><video playsinline muted loop preload="metadata" poster="/img/lector/hears-the-verse-poster.jpg"><source src="/lector/hears-the-verse.mp4" type="video/mp4">Your browser cannot play this film. <a href="/lector/hears-the-verse.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play: Hears the verse." hidden>{I["play"]}</button></div></div><p class="cap"><b>Hears the verse.</b> &ldquo;Turn with me to Romans eight twenty-eight&rdquo; &mdash; and it is on the screens.</p></li>
      <li class="reveal"><div class="window film-device"><div class="bar" aria-hidden="true"><i></i><i></i><i></i><span>Lector</span></div><div class="pane"><video playsinline muted loop preload="metadata" poster="/img/lector/follows-the-reading-poster.jpg"><source src="/lector/follows-the-reading.mp4" type="video/mp4">Your browser cannot play this film. <a href="/lector/follows-the-reading.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play: Follows the reading." hidden>{I["play"]}</button></div></div><p class="cap"><b>Follows the reading.</b> The verse being read lights up; the page turns itself.</p></li>
      <li class="reveal"><div class="window film-device"><div class="bar" aria-hidden="true"><i></i><i></i><i></i><span>Lector</span></div><div class="pane"><video playsinline muted loop preload="metadata" poster="/img/lector/quoted-poster.jpg"><source src="/lector/quoted.mp4" type="video/mp4">Your browser cannot play this film. <a href="/lector/quoted.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play: Catches a quote." hidden>{I["play"]}</button></div></div><p class="cap"><b>Catches a quote.</b> No chapter and verse said, and Philippians 4:13 is found from its words.</p></li>
      <li class="reveal"><div class="window film-device"><div class="bar" aria-hidden="true"><i></i><i></i><i></i><span>Lector</span></div><div class="pane"><video playsinline muted loop preload="metadata" poster="/img/lector/runs-the-song-poster.jpg"><source src="/lector/runs-the-song.mp4" type="video/mp4">Your browser cannot play this film. <a href="/lector/runs-the-song.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play: Runs the song." hidden>{I["play"]}</button></div></div><p class="cap"><b>Runs the song.</b> Lyrics in parts, each slide drawn as the screens will show it.</p></li>
    </ul>
  </div>
</section>
<section class="section">
  <div class="wrap">
    {section_head("Stage and remote", "On the stage, <em>and in your pocket.</em>", "The stage screen on a display or an iPad on the music stand: the verse, what is next, the clock, the countdown and a word from the desk. The remote on any phone on the church&rsquo;s Wi-Fi, unlocked with a PIN.")}
    <div class="pair reveal">
      <figure><div class="tablet"><img src="/img/lector/stage.png" alt="Lector&rsquo;s stage screen on an iPad: Romans 8:28 to 30, a message from the desk, the clock, the sermon countdown and the hymn coming next" width="2360" height="1640" loading="lazy" decoding="async"></div><figcaption>The stage screen, on an iPad</figcaption></figure>
      <figure>{phone("/img/lector/remote.png", "Lector&rsquo;s remote on a phone: what is on the screens, Clear, Black, Logo, previous, next, Live, and the service")}<figcaption>The remote, on a phone</figcaption></figure>
    </div>
  </div>
</section>
{story("Why Lector", "The verse should not be late.",
    "<p>Every church has watched a volunteer type a reference while the preacher moves on. Presentation software treats scripture as one more slide to prepare. Lector treats it as something that happens live: it hears the reference, finds the verse and offers it, and the operator&rsquo;s job becomes one keystroke. When the preacher wanders off the plan, the screens still keep up.</p><p>The rest of the service is there too, in one running order: the songs, the announcements, the offering slides, the video. The stage screen shows the speaker the verse, what is next, the notes and a countdown &mdash; on a display, or an iPad on the music stand &mdash; and a phone remote or a Stream Deck drives it from anywhere in the room.</p>",
    mac("/img/lector/bible.png", "Psalm 23 in Lector&rsquo;s Bible tab, with the verses most often read with it underneath"))}
{trust("Private by design. <em>Nothing leaves the room.</em>",
    check_list(["Speech recognition runs on the Mac. The sermon is never sent anywhere to be understood.", "Four Bibles are on the disk and work with no internet: the King James, the American Standard, the Berean Standard and the World English Bible. Licensed translations arrive a verse at a time.", "The sermon write-up is off until the church turns it on, and the switch says plainly what leaves the computer when it does.", "The phone remote and the stage display run over the church&rsquo;s own Wi-Fi, with a PIN.", "Lector backs itself up every day into Documents, and the work comes back on a new computer from one file.", "No account, no analytics, no tracking. Nothing to sign up for."]),
    f'{DOWNLOAD}<a class="btn btn-line" href="/lector/privacy">Privacy policy</a><a class="btn btn-line" href="/contact?topic=Lector">Ask about Lector {ARR}</a>')}
<section class="section">
  <div class="wrap">
    {section_head("Specifications", "What you <em>need to know.</em>")}
    <dl class="specs reveal">
      <div><dt>Price</dt><dd>Free. No account, no subscription, no ads.</dd></div>
      <div><dt>Requires</dt><dd>macOS 13 or later on a Mac with Apple silicon (M1 or later). Windows coming soon.</dd></div>
      <div><dt>Download</dt><dd>{LECTOR_SIZE}. The accurate recogniser (660 MB) downloads once in the background; Listen works before it arrives.</dd></div>
      <div><dt>Bibles included</dt><dd>King James, American Standard, Berean Standard and World English, all offline. Licensed translations arrive a verse at a time; API.Bible and the ESV with the church&rsquo;s own free key.</dd></div>
      <div><dt>Screens</dt><dd>Up to eight: any display on the Mac, and any browser source in OBS, vMix or a TV. A stage display and a phone remote over the church&rsquo;s Wi-Fi.</dd></div>
      <div><dt>Brings in</dt><dd>Lyrics as text, ChordPro or OpenLyrics; PowerPoint, Keynote, PDF and pictures as slides; video, audio and pictures as media.</dd></div>
      <div><dt>Speech</dt><dd>On the Mac, in English, any accent. Nothing recorded, nothing uploaded.</dd></div>
      <div><dt>Backups</dt><dd>Daily, into Documents &rsaquo; Lector Backups, or a folder in iCloud Drive, OneDrive or Google Drive. One file restores a new computer.</dd></div>
    </dl>
  </div>
</section>
{closing("Download", "Free for Mac. <em>Today.</em>",
    f"Lector {LECTOR_VERSION} &middot; {LECTOR_SIZE} &middot; macOS 13 or later on a Mac with Apple silicon. Open the file, drag Lector to Applications, and the first screen sets up the church in a minute.",
    f'{DOWNLOAD}{WINDOWS_SOON}<a class="btn btn-line" href="/contact?topic=Lector">Questions? Write to us {ARR}</a>')}
'''
page("/lector", "Lector · The church presenter that listens", "Lector is a free church presentation app for Mac that runs the whole service — lyrics, slides, videos, the stage screen and the stream — and hears the scripture being preached, so the verse is on the screens the moment it is spoken. Recognition runs on the Mac; nothing leaves the room.", LECTOR, current="/work", image="/img/lector/icon.png", theme="t-lector")

# ---------------------------------------------------------------- papersuite
PAPERSUITE = f'''{app_hero("papersuite", "Every document, in one place.",
    "Write the note. Scan the page, fill in the form, sign the PDF, and ask your own notes what you said last month. Set the reminder beside it, and keep your habits there too. PaperSuite holds every document in one place, on your iPhone and iPad.",
    (f'<a class="btn btn-dark btn-store" href="{APPS["papersuite"]["store"]}">{I["apple"]} Download on the App Store</a>' if APPS["papersuite"]["live"] else f'<a class="btn btn-dark" href="/contact?topic=PaperSuite">Notify me at launch {ARR}</a>') + '<a class="btn btn-line" href="#features">What it does</a>', ["iPhone", "iPad"])}

<section>
  <div class="wrap">
    {stage(phones(("/img/papersuite/02-pdf-hub.png", "PaperSuite PDF Hub: scan, photos to PDF, merge, sign and convert"), ("/img/papersuite/03-notes.png", "PaperSuite notes: due today, pinned and today&rsquo;s reminders"), ("/img/papersuite/05-ask.png", "PaperSuite Ask: a question answered from your own notes")))}
  </div>
</section>

<section class="section" id="features">
  <div class="wrap">
    {section_head("Notes, documents and habits", "Write it. Scan it. <em>Sign it.</em>", "Notes, PDFs, reminders and habits in one app, so the paperwork of a week stops living in five.")}
    {features(
        ("type", "Notes that keep up", "Headings, checklists, colour and photos as you type. Folders, pins and today&rsquo;s reminders sit at the top, so the note you need is the first one you see. Export any note as text or PDF."),
        ("hand", "Fill in and sign PDFs", "Type into the form, draw your signature once and place it on the page in black or blue ink. It stays a real PDF, ready to send back. Part of PaperSuite Pro."),
        ("layers", "Every PDF tool in one place", "Scan pages with Apple&rsquo;s own document scanner, turn photos into PDFs, merge files, and convert Word, Excel and more."),
        ("lyrics", "Ask your notes anything", "Ask a question with PaperSuite Pro and get an answer drawn only from your own writing. When your notes do not know, it says so instead of making something up."),
        ("bell", "Reminders that ring", "Put a time on anything worth remembering. The reminder rings when it should, and stays beside the note it belongs to."),
        ("check", "Habits and streaks", "Daily check-ins, counted targets and 7, 30, 60 or 90-day challenges, with a month at a glance that shows what you actually did."))}
  </div>
</section>
{story("Why PaperSuite", "One place for everything <em>on paper.</em>",
    "<p>Most of what we keep is paper in some form: the notes from the meeting, the lease to sign, the form to send back, and the reminder to do it by Friday. They usually live in five different apps. PaperSuite keeps them together, on your phone, and lets you ask your own notes what you wrote, with answers drawn only from your writing.</p>",
    f'<div class="devices">{phone("/img/papersuite/01-pdf-editor.png", "Filling in a lease renewal PDF in PaperSuite")}{phone("/img/papersuite/04-note.png", "A PaperSuite note with decisions and a checklist")}</div>')}

<section class="section">
  <div class="wrap">
    {section_head("Beside your notes", "Beside your notes. <em>Reminders, habits and progress.</em>")}
    <ul class="gallery three" data-stagger>
      <li class="reveal">{phone("/img/papersuite/06-reminder.png", "Setting a reminder in PaperSuite")}<p class="cap">Reminders</p></li>
      <li class="reveal">{phone("/img/papersuite/07-habits.png", "PaperSuite habits: today&rsquo;s check-ins and streaks")}<p class="cap">Habits</p></li>
      <li class="reveal">{phone("/img/papersuite/08-progress.png", "PaperSuite progress: the month at a glance")}<p class="cap">Progress</p></li>
    </ul>
  </div>
</section>
{trust("Private by design. <em>Yours, on your phone.</em>",
    check_list(["No account needed. Sign in with Apple only if you want your notes and habits backed up and on your other devices.", "No advertising, no analytics, no tracking software of any kind.", "Scans, photos, PDFs and signatures stay on the phone, and are shared only when you choose to share them.", "Ask AI asks your permission before anything is sent, and sends only what that question needs."]),
    f'<a class="btn btn-dark" href="/contact?topic=PaperSuite">Ask about PaperSuite {ARR}</a><a class="btn btn-line" href="/papersuite/privacy">Privacy policy</a>')}
'''
page("/papersuite", "PaperSuite · Every document, in one place", "PaperSuite is an app for iPhone and iPad for everything on paper: notes with photos and reminders, document scanning, filling in, signing, merging and converting PDFs, questions answered from your own notes, and habits with streaks. " + ("Available on the App Store." if APPS["papersuite"]["live"] else "Coming soon."), PAPERSUITE, current="/work", image="/img/papersuite/icon.png", theme="t-papersuite")

# ---------------------------------------------------------------- kilojo
KILOJO = f'''{app_hero("kilojo", "A food diary that reads your plate.",
    "Photograph a meal and Kilojo estimates the calories and macronutrients. Scan a barcode and it takes the figures straight off the packet. Everything it produces is editable, because an estimate you cannot correct is a guess you are stuck with.",
    f'<a class="btn btn-dark btn-store" href="{KILOJO_STORE}">{I["apple"]} Download on the App Store</a><a class="btn btn-line" href="/kilojo/privacy">How your data is handled</a>', ["iPhone"])}

<section>
  <div class="wrap">
    {stage(phones(("/img/kilojo/1-today.png", "Kilojo today screen"), ("/img/kilojo/2-snap-your-meal.png", "Kilojo photographing a meal"), ("/img/kilojo/3-progress.png", "Kilojo progress screen")))}
  </div>
</section>

<section class="section">
  <div class="wrap">
    {facts(("3", "ways to log a meal: a photo, a barcode, or typed"), ("216", "everyday meals in the built-in cookbook"), ("7", "days planned at a time, four meals a day"), ("0", "ads or trackers"))}
  </div>
</section>

<section class="section dark on-stage" id="film">
  <div class="wrap">
    <div class="film">
      <div><p class="kicker reveal">See it in action</p><h2 class="words">Kilojo <em>in a minute.</em></h2><p class="lead reveal">Photographing a plate of rice, the estimate, checking the numbers, the day&rsquo;s meals, then the week&rsquo;s plan and the progress. Recorded on an iPhone, as it runs.</p></div>
      <div class="device film-device reveal"><div class="screen"><video controls playsinline preload="metadata" poster="/img/kilojo/demo-poster.jpg"><source src="/kilojo/demo.mp4" type="video/mp4">Your browser cannot play this video. <a href="/kilojo/demo.mp4">Open it directly.</a></video><button class="play" type="button" aria-label="Play the Kilojo demo" hidden>{I["play"]}</button></div></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    {section_head("Three ways in, and a plan", "Photograph it, scan it, say it. <em>Or plan the week.</em>")}
    {features(
        ("camera", "Point at the plate", "For food that never had a label: a plate of rice, a takeaway, someone else&rsquo;s cooking. Kilojo itemises what it can see and shows its working, so you can see why a number came out as it did."),
        ("barcode", "Read the packet", "A barcode gives the manufacturer&rsquo;s own figures, which beats any estimate from a photograph. Instant, and free to run."),
        ("type", "Or just say it", "Sometimes you know. Type the name and the numbers, and log a repeat of it in one tap for as long as you keep eating it."),
        ("calendar", "Plan the week", "Seven days, four slots each. Pick from meals you have logged or a cookbook of 216 everyday ones, or let Kilojo fill the empty slots to your target and edit what it picked."),
        ("leaf", "Your way of eating", "Vegetarian, vegan, pescatarian, gluten-free, dairy-free, keto, high-protein or low-carb &mdash; every filter has real options for every meal of the day."),
        ("scale", "Where you are heading", "A goal weight with the distance still to go, BMI on the WHO scale for context, and a weight trend that reads the line, not any one morning."))}
  </div>
</section>
{story("Accuracy", "What a photograph <em>cannot tell you.</em>",
    "<p>A picture does not contain the portion. A bowl of rice can hold twice what it appears to, and no amount of cleverness recovers information the camera never captured. Kilojo estimates, and sometimes it is wrong.</p><p>So it is built to be corrected: every figure is editable, it says how confident it is, and it shows the portion it assumed for each item rather than handing down a total. Tell it &ldquo;one cup of rice&rdquo; and the estimate becomes arithmetic. Kilojo is a counting tool, not medical advice.</p>",
    f'<div class="devices">{phone("/img/kilojo/4-plan.png", "Kilojo meal plan for the week")}{phone("/img/kilojo/3-progress.png", "Kilojo progress")}</div>')}
{trust("Private by design. <em>Your diary is yours.</em>",
    check_list(["No advertising, no analytics, no tracking software of any kind.", "Meal photographs are sent for analysis carrying the picture and your typed hint, not your name or email.", "Barcode lookups send the number on the packet and nothing more.", "Erase everything, or delete the account outright, from inside the app. Both reach the server, not just the phone."]),
    '<a class="btn btn-line" href="/kilojo/privacy">Privacy policy</a><a class="btn btn-line" href="/kilojo/terms">Terms of use</a>')}
'''
page("/kilojo", "Kilojo · A food diary that reads your plate", "Kilojo photographs a meal and estimates calories and macros, scans barcodes for the packet's own figures, and keeps every number editable. Available on the App Store for iPhone.", KILOJO, current="/work", image="/img/kilojo/icon.png", theme="t-kilojo")

# ---------------------------------------------------------------- inner room (Secret Place until 2026-10-23)
# On the App Store since 2026-11 (version 1.0); Google Play still to come, so it stays marked as coming.
STORES_SOON = (f'<a class="btn btn-dark btn-store" href="{APPS["innerroom"]["store"]}">{I["apple"]} Download on the App Store</a>'
               '<span class="btn btn-line btn-soon" aria-disabled="true">Google Play <small>Coming soon</small></span>')
INNERROOM = f'''{app_hero("innerroom", "A quiet place to read, pray <em>and listen.</em>",
    "Inner Room is a free Christian devotional app for iPhone and Android. The Bible and its study work without the internet, what you write stays on your phone and in your own backups, and there are no ads, no account and no subscription.",
    f'{STORES_SOON}<a class="more" href="#features"><span>What it does</span>{ARR}</a>', ["iPhone", "Android"])}

<section>
  <div class="wrap">
    {stage(phones(("/img/innerroom/01-bible.png", "Inner Room reading John 15 in the Berean Standard Bible, in the night theme"), ("/img/innerroom/02-prayer.png", "Inner Room Build: prayer points, declarations, fasting, answered prayers and meditation"), ("/img/innerroom/03-words.png", "Inner Room showing the Greek word behind &ldquo;fruit&rdquo; in John 15")), theme="t-innerroom")}
  </div>
</section>

<section class="section">
  <div class="wrap">
    {facts(("4", "Bibles on the phone, read with no internet"), ("114,380", "cross-references between verses"), ("732", "readings in Spurgeon&rsquo;s Morning and Evening"), ("0", "ads, accounts or subscriptions"))}
  </div>
</section>

<section class="section" id="features">
  <div class="wrap">
    {section_head("Read and study", "The Bible, <em>down to the original words.</em>", "Four Bibles are built in and work anywhere. Beneath the English, the Hebrew and Greek are there for anyone who wants to look closer.")}
    {features(
        ("book", "Four Bibles, offline", "The King James, Berean Standard, World English and American Standard, each with its publisher&rsquo;s own marks, such as the translators&rsquo; italics in the King James and the words of Jesus in red, if you want them. Search, highlight, bookmark and keep a note on any verse."),
        ("type", "The original words", "Open a verse word by word in Hebrew, Aramaic or Greek, with how each word sounds, what it means and its grammar in plain words. Brown-Driver-Briggs, Strong&rsquo;s and Abbott-Smith are a tap away."),
        ("link", "Cross-references", "Every verse leads to the passages that speak to it, from OpenBible.info&rsquo;s cross-references, all on the phone."),
        ("calendar", "Morning and Evening", "Charles Spurgeon&rsquo;s readings for every morning and evening of the year, and reading plans such as the Bible in a year, or one you make yourself."),
        ("headphones", "Listen", "Hear the King James read in a natural AI voice, with or without music, each verse lit as it is read. It moves on to the next chapter by itself and keeps playing with the screen locked."),
        ("globe", "More translations online", "Modern translations from YouVersion, and the New Living Translation from Tyndale, are read live with each publisher&rsquo;s notice and never stored on the phone."))}
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    {section_head("Library", "Books and commentaries, <em>when you want them.</em>", "Each one is downloaded only when you choose it, and stays on the phone to read without the internet.")}
    {features(
        ("learn", "16 commentaries", "Matthew Henry, Spurgeon&rsquo;s Treasury of David, Calvin, Keil and Delitzsch, Lightfoot, the Tyndale study notes and more, beside the chapter you are reading. The search in Bible resources finds one even when its name is misspelt."),
        ("list", "Classic Christian books", "39 books by writers such as Andrew Murray, E. M. Bounds and Smith Wigglesworth, 22 of them also read aloud by LibriVox volunteers."),
        ("play", "BibleProject videos", "BibleProject&rsquo;s short animated overview of each book of the Bible, offered as you start the book and played in YouTube&rsquo;s own player."))}
  </div>
</section>

<section class="section">
  <div class="wrap">
    {section_head("Pray and keep", "Your prayers, <em>and the answers.</em>", "Notes, prayers, declarations and fasts in one place, kept on your phone and backed up with it.")}
    {features(
        ("sunrise", "Quiet time", "A daily quiet time: worship, a passage of Scripture, and room to write what it said to you."),
        ("lyrics", "Notes and journal", "Study notes, sermon notes and a journal, linked to the verses they mention. Record a voice note straight into a note or a prayer."),
        ("heart", "Prayer", "Prayer points for yourself, your family, work, church and nation. Mark a prayer answered with what happened, and look back on every answer together."),
        ("voice", "Declarations", "Your own declarations with the Scriptures behind them, one at a time in large type, or read aloud, on iPhone in a natural voice that runs on the phone."),
        ("timer", "Fasting", "Choose the kind of fast, its length, purpose and prayer points, or start from the Daniel or Esther fast. A short health note comes first."),
        ("leaf", "Meditation and memorising", "Dwell on one verse at a time, a different word stressed with each tap, with music, a song of your own or a video playing, a quiet timer and a place to write. Learn verses by heart from their first letters or with gaps to fill."))}
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    {section_head("Sermons and reminders", "Every sermon, <em>with your notes in it.</em>")}
    {features(
        ("play", "Search and play YouTube", "Search YouTube for a sermon, a worship song or a whole playlist, or paste a link. It plays in YouTube&rsquo;s own player inside the app, picks up where you stopped and plays on to the next video, and each note keeps the moment it was written, a tap from hearing it again."),
        ("podcast", "Podcasts and audio", "Find a preacher&rsquo;s podcast or add a church&rsquo;s audio link, or play your own songs from Files. Episodes play on to the next and keep playing with the screen locked, and a folder plays through in order."),
        ("bell", "Reminders and a prayer alarm", "Reminders for a quiet time, a prayer point or the end of a fast. On iPhone with iOS 26 or later, a prayer alarm rings like the Clock app, even on Silent."))}
  </div>
</section>
{trust("Private by design. <em>Yours, on your phone.</em>",
    check_list(["Free, with no ads, no account, no subscription and nothing to buy.", "What you write stays on your phone and in your own backups. Avodahsoft never receives it.", "No analytics, no crash reporting and no tracking of any kind.", "Backed up with your phone to your own iCloud or Google account, with a daily copy in your iCloud Drive on iPhone, and exported to one file whenever you want.", "A Face ID, Touch ID, fingerprint or passcode lock, if you want one.", "Online Bibles, sermons and searches send only what each one needs, and the privacy policy says exactly what."]),
    '<a class="btn btn-line" href="/innerroom/privacy">Privacy policy</a><a class="btn btn-line" href="/innerroom/terms">Terms of use</a><a class="btn btn-line" href="/innerroom/credits">Credits and licences</a>', flush=False)}
<section class="section">
  <div class="wrap">
    {section_head("Specifications", "What you <em>need to know.</em>")}
    <dl class="specs reveal">
      <div><dt>Price</dt><dd>Free. No ads, no account, no subscription and no in-app purchases. Podcasts and videos come from their publishers and may carry their own ads.</dd></div>
      <div><dt>Devices</dt><dd>iPhone and Android phones.</dd></div>
      <div><dt>Bibles included</dt><dd>King James, Berean Standard, World English and American Standard, all offline. The translators&rsquo; italics in the King James and American Standard, and the words of Jesus in red, as a setting, in the King James, World English and Berean Standard. More translations online from YouVersion and Tyndale.</dd></div>
      <div><dt>Study</dt><dd>Hebrew, Aramaic and Greek word by word, with Brown-Driver-Briggs, Strong&rsquo;s, Abbott-Smith and OpenBible.info&rsquo;s cross-references.</dd></div>
      <div><dt>Daily reading</dt><dd>Spurgeon&rsquo;s Morning and Evening, reading plans, and your own plans.</dd></div>
      <div><dt>Library</dt><dd>16 commentaries and 39 classic Christian books, 22 of them read aloud, each downloaded when you want it.</dd></div>
      <div><dt>Backups</dt><dd>A daily copy on the phone and, on iPhone, in your own iCloud Drive. The phone&rsquo;s own iCloud or Google backup, and an export to one file at any time. The switches are in More &rsaquo; Backup.</dd></div>
      <div><dt>YouTube</dt><dd>Inner Room uses YouTube API Services for its search, and videos play in YouTube&rsquo;s own player. By using these features you agree to the <a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a>; Google&rsquo;s <a href="https://policies.google.com/privacy" rel="noopener">Privacy Policy</a> applies to what YouTube collects. Details are in Inner Room&rsquo;s <a href="/innerroom/privacy">privacy policy</a> and <a href="/innerroom/terms">terms of use</a>.</dd></div>
      <div><dt>Language</dt><dd>English.</dd></div>
      <div><dt>Support</dt><dd><a href="mailto:{SUPPORT}">{SUPPORT}</a></dd></div>
    </dl>
  </div>
</section>
{closing("Availability", "Free on iPhone. <em>Android soon.</em>",
    f"Inner Room is free on the App Store, and coming to Google Play. Questions are welcome at {SUPPORT}.",
    f'<a class="btn btn-dark btn-store" href="{APPS["innerroom"]["store"]}">{I["apple"]} Download on the App Store</a><a class="btn btn-line" href="mailto:{SUPPORT}">Write to us {ARR}</a><a class="btn btn-line" href="/innerroom/privacy">Privacy policy</a><a class="btn btn-line" href="/innerroom/terms">Terms of use</a><a class="btn btn-line" href="/innerroom/credits">Credits and licences</a>')}
'''
page("/innerroom", "Inner Room · A quiet place to read, pray and listen", "Inner Room is a free Christian devotional app for iPhone and Android. Four Bibles offline with the original Hebrew and Greek, notes, prayer, declarations, fasting, sermons and a prayer alarm, with no ads and no account. On the App Store now, and coming to Google Play.", INNERROOM, current="/work", image="/img/innerroom/icon.png", theme="t-innerroom")

# ---------------------------------------------------------------- goldbill (Invorra until 2026-11-29)
# Every claim is one the app makes in its App Store text (~/Desktop/Invoicing docs/STORE-TEXT.md, 29 November 2026).
# This page is also the App Store Support URL, so it always carries a way to reach support.
GB_STORE = (f'<a class="btn btn-dark btn-store" href="{APPS["goldbill"]["store"]}">{I["apple"]} Download on the App Store</a>' if APPS["goldbill"]["live"]
            else f'<a class="btn btn-dark" href="/contact?topic=Goldbill">Notify me at launch {ARR}</a>')
GOLDBILL = f'''{app_hero("goldbill", "Invoices and quotes, <em>between jobs.</em>",
    "Goldbill makes Australian tax invoices and quotes in a few taps on your iPhone. GST and your ABN are worked out for you, your PayID and bank details are on every PDF, and Home shows who still owes you. There is no account, and it works with no signal.",
    GB_STORE + '<a class="btn btn-line" href="#support">Support</a>', ["iPhone", "Australia"])}

<section>
  <div class="wrap">
    {stage(phones(("/img/goldbill/02-invoices.png", "Goldbill invoices: draft, due soon, overdue and paid"), ("/img/goldbill/01-home.png", "Goldbill Home: what is owed to you, what is overdue and what is due this week"), ("/img/goldbill/04-pdf.png", "A Goldbill tax invoice as a PDF, with the GST and how to pay")), theme="t-goldbill")}
  </div>
</section>

<section class="section" id="features">
  <div class="wrap">
    {section_head("Correct by default", "A proper tax invoice. <em>In under a minute.</em>", "Type a client once and Goldbill remembers them. The next invoice to the same customer takes under a minute.")}
    {features(
        ("check", "Tax invoice, the Australian way", "&ldquo;Tax invoice&rdquo; wording, your ABN and GST worked out for you, Australian dates and the 1 July to 30 June financial year."),
        ("tag", "Paid straight to your account", "Your PayID and bank details are on every invoice, so customers pay you directly, with no fees taken."),
        ("mail", "Sent where they already are", "A clean PDF through Messages, WhatsApp, Mail, AirDrop, Files or print. Turn a quote into an invoice in one tap."),
        ("list", "Who owes you, at a glance", "Draft, sent, overdue, part paid and paid on every invoice, and &ldquo;Owed to you&rdquo; at the top of Home."),
        ("camera", "Expenses and receipts", "Keep your costs beside your income, with the GST you paid. On Pro, scan a receipt and its total and date are read on the phone."),
        ("calendar", "Reports and repeats", "On Pro, an income and GST report to help with your BAS, a Xero export, deposits and repeating invoices."))}
  </div>
</section>
{story("Your look", "Your logo and colour. <em>Six layouts.</em>",
    "<p>The free plan prints a clean Classic invoice. Plus adds your logo and colour, removes the Goldbill line and adds the Sidebar and Ledger layouts. Pro has all six, with Banner, Bold and Boutique. A layout that is not on your plan prints as Classic, so sending is never held up.</p>",
    f'<div class="devices">{phone("/img/goldbill/06-invoice-look.png", "Choosing an invoice layout in Goldbill: Classic, Sidebar, Ledger and more")}{phone("/img/goldbill/03-editor.png", "Writing an invoice in Goldbill: the client, the lines and the GST")}</div>')}
{trust("Your work stays yours. <em>On your phone.</em>",
    check_list(["No account and no sign-up. Everything you make is kept on your iPhone.", "A copy goes to your own iCloud, and you can save a backup file whenever you want one.", "No advertising, no analytics and no tracking. Avodahsoft never receives your invoices, clients or figures.", "Export is free on every plan, always."]),
    '<a class="btn btn-line" href="/goldbill/privacy">Privacy policy</a><a class="btn btn-line" href="/goldbill/terms">Terms of use</a>', flush=False)}
<section class="section">
  <div class="wrap">
    {section_head("Plans and details", "What you <em>need to know.</em>")}
    <dl class="specs reveal">
      <div><dt>Device</dt><dd>iPhone.</dd></div>
      <div><dt>Where</dt><dd>Australia only: made for Australian businesses, GST and the Australian financial year.</dd></div>
      <div><dt>Free</dt><dd>10 invoices and 10 quotes a month. Go over and your work saves as a draft, never lost or held back.</dd></div>
      <div><dt>Plus</dt><dd>A$4.99 a month or A$39.99 a year. 30 invoices a month and unlimited quotes, your logo and colour with no Goldbill line, three layouts and custom fields.</dd></div>
      <div><dt>Pro</dt><dd>A$9.99 a month or A$79.99 a year. Unlimited invoices, all six layouts, deposits and repeating invoices, the income and GST report, the Xero export and receipt scanning.</dd></div>
      <div><dt>Subscriptions</dt><dd>Through Apple, renewing automatically unless cancelled at least 24 hours before the end of the period. Manage or cancel them in your App Store account settings.</dd></div>
      <div><dt>Your data</dt><dd>On your iPhone, in your own iCloud and in any backup file you save. No internet is needed to make or send an invoice.</dd></div>
      <div><dt>Language</dt><dd>English (Australia).</dd></div>
      <div id="support"><dt>Support</dt><dd><a href="mailto:{SUPPORT}">{SUPPORT}</a>, or the <a href="/contact?topic=Goldbill">contact form</a>.</dd></div>
    </dl>
  </div>
</section>
{closing("Support", "Questions about Goldbill? <em>Write to us.</em>",
    f"Tell us what you were doing and what you saw, and we will help you sort it out. Write to {SUPPORT} or use the form.",
    f'<a class="btn btn-dark" href="/contact?topic=Goldbill">Contact support {ARR}</a><a class="btn btn-line" href="mailto:{SUPPORT}">{SUPPORT}</a><a class="btn btn-line" href="/goldbill/privacy">Privacy policy</a><a class="btn btn-line" href="/goldbill/terms">Terms of use</a>')}
'''
page("/goldbill", "Goldbill · Invoices and quotes, between jobs", "Goldbill makes Australian tax invoices and quotes on iPhone: GST and your ABN worked out, PayID and bank details on every PDF, and who still owes you on Home. No account, and it works with no signal. " + ("Available on the App Store in Australia." if APPS["goldbill"]["live"] else "Coming soon to the App Store in Australia."), GOLDBILL, current="/work", image="/img/goldbill/icon.png", theme="t-goldbill")

# ---------------------------------------------------------------- apps (/work)
WORK = f'''
<section class="page-head">
  <div class="wrap">
    <p class="kicker reveal">Apps</p>
    <h1 class="words">Products <em>designed and built in-house.</em></h1>
    <p class="lead reveal" style="--i:2">An app is listed here once it is in testers&rsquo; hands, and marked available once it is on the App Store or ready to download.</p>
  </div>
</section>
<section class="section flush-top">
  <div class="wrap">
    <div class="tiles" data-stagger>
      {tile("gigpal", "Music practice: stem separation, chords, key and tempo, metronome, tuner, piano, recorder and setlists.")}
      {tile("kilojo", "Photo estimates, barcode scanning, a weekly meal plan, and numbers you can always edit.")}
      {tile("papersuite", "Notes, scans and PDFs in one app: fill in, sign, merge and convert documents, with reminders and habits alongside.")}
      {tile("lector", "Church presentation for Mac that hears the scripture being preached and puts the verse on the screens, with lyrics, slides, video, up to eight screens and a stage display. Free.")}
      {tile("innerroom", "A free Christian devotional app for iPhone and Android. Four Bibles offline with the original Hebrew and Greek, notes and a journal, prayer, declarations, fasting, sermons and a prayer alarm.", wide=True)}
      {tile("goldbill", "Australian tax invoices and quotes on iPhone: GST and your ABN worked out, PayID and bank details on every PDF, and who still owes you on Home. No account, and it works with no signal.", wide=True)}
    </div>
  </div>
</section>
{closing("Custom development", "Need an app <em>built to this standard?</em>", "The process behind our own products is available for yours. And if one of these apps is the product you need, it may be available to acquire.", f'<a class="btn btn-dark" href="/contact?topic=New%20project">Start a project {ARR}</a><a class="btn btn-line" href="/contact?topic=Acquisition">Enquire about acquisitions</a>')}
'''
page("/work", "Apps", "The apps Avodahsoft designs, builds and publishes. " + APPS_NOW + ".", WORK, current="/work")

# ---------------------------------------------------------------- services
SERVICES = f'''
<section class="page-head">
  <div class="wrap">
    <p class="kicker reveal">Services</p>
    <h1 class="words">From first idea <em>to the App Store.</em></h1>
    <p class="lead reveal" style="--i:2">We design and build software for clients, offer our own apps for acquisition, and provide practical training in app development.</p>
  </div>
</section>

<section class="section flush-top" id="build">
  <div class="wrap split top">
    <div><p class="kicker reveal">Custom software development</p><h2 class="words" style="margin-top:20px">Your product, <em>designed and built end to end.</em></h2></div>
    <div>
      <p class="lead reveal">We partner with founders and businesses to take an idea from first design to App Store release. Every engagement has a written scope, a fixed price and a working build every week.</p>
      <div class="reveal" style="margin-top:36px">{check_list(["Product strategy and interface design", "Apps for iPhone, iPad, Android, Mac, Windows and the web", "Accounts, sync, subscriptions and payments", "App Store submission, privacy disclosures and review", "Documented handover of code, accounts and signing keys"])}</div>
      <div class="actions reveal" style="margin-top:40px"><a class="btn btn-dark" href="/contact?topic=New%20project">Start a project {ARR}</a></div>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    {section_head("Process", "Four stages. <em>No surprises.</em>", "Client work remains confidential unless a client chooses otherwise. The process is the same for every engagement.")}
    {steps(
        ("Scope", "Screens, states and exclusions are documented, and a fixed price is agreed against them before work begins."),
        ("Build", "A working build on your own device every week, so issues surface early and decisions stay yours."),
        ("Release", "App Store listing, privacy disclosures and App Review are part of the engagement, not an extra."),
        ("Handover", "You own the repository, accounts and signing keys, documented for any developer to continue."))}
  </div>
</section>

<section class="section" id="acquire">
  <div class="wrap split top">
    <div><p class="kicker reveal">Acquisitions</p><h2 class="words" style="margin-top:20px">Acquire an app <em>outright.</em></h2></div>
    <div>
      <p class="lead reveal">Our apps are available to acquire, in whole or in part. Each sale includes the codebase, documentation, store listings and revenue history where it exists, with a managed transition for existing users.</p>
      <p class="reveal muted" style="margin-top:20px">Enquiries are handled confidentially.</p>
      <div class="actions reveal" style="margin-top:36px"><a class="btn btn-dark" href="/contact?topic=Acquisition">Enquire about acquisitions {ARR}</a><a class="btn btn-line" href="/work">View our apps</a></div>
    </div>
  </div>
</section>

<section class="section flush-top" id="training">
  <div class="wrap">
    <div class="panel split top reveal">
      <div><p class="kicker">Training</p><h2 style="margin-top:20px">Learn to build apps.</h2></div>
      <div>
        <p class="lead">Practical training in software development for individuals and teams, taught from production apps: product design, engineering and App Store release.</p>
        <div class="actions" style="margin-top:36px"><a class="btn btn-dark" href="/contact?topic=Training">Ask about training {ARR}</a></div>
      </div>
    </div>
  </div>
</section>
{closing("Get started", "Tell us about <em>your project.</em>", "Share the idea, the audience and the timeline. We will reply with a clear view of scope, cost and fit.", f'<a class="btn btn-dark" href="/contact?topic=New%20project">Start a project {ARR}</a><a class="btn btn-line" href="mailto:{MAIL}">{MAIL}</a>')}
'''
page("/services", "Services", "Custom software development for iPhone, iPad, Android, Mac, Windows and the web, app acquisitions, and practical training in app development. Written scope, fixed price, weekly builds and full handover.", SERVICES, current="/services")

# ---------------------------------------------------------------- company (/studio)
STUDIO = f'''
<section class="page-head">
  <div class="wrap split">
    <div>
      <p class="kicker reveal">Company</p>
      <h1 class="words">Our work is <em>our service.</em></h1>
      <p class="lead reveal" style="--i:2">Avodah is an old word that means both work and service, and it is how we build: every app made with care for the people who rely on it, and looked after for years. We design and build for iPhone, iPad, Android, Mac, Windows and the web, for clients and under our own name; we offer our apps for acquisition, and we teach people to build their own.</p>
    </div>
    <div class="brand-panel dark reveal" aria-hidden="true">
      {logo("panel")}
      <span class="name wm"><b>Avodah</b>soft</span>
      <span class="means"><span>Work</span><span>Service</span><span>Care</span></span>
    </div>
  </div>
</section>

<section class="section flush-top">
  <div class="wrap">
    {section_head("Principles", "Quality is in <em>the details.</em>", "The empty state, the error message, the second tap that should have been one. Few people notice them, and they decide whether software feels finished. We hold every product to that standard, ours or yours.")}
    {features(
        ("mail", "Direct access", "You deal directly with engineering, without account managers or intermediaries."),
        ("build", "Fixed scope and price", "Scope is agreed in writing before work begins, and the price changes only with your approval."),
        ("ship", "Weekly builds", "Working software on your own device every week, from the first week."),
        ("hand", "Full ownership", "Code, accounts and signing keys are yours, documented for any developer to continue."),
        cls="four")}
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    {section_head("Services", "One company. <em>Four disciplines.</em>")}
    {offers()}
  </div>
</section>
{closing("Contact", "Work <em>with us.</em>", "New products, acquisitions or training. Tell us what you have in mind and you will receive a considered reply, usually within one business day.", f'<a class="btn btn-dark" href="/contact">Get in touch {ARR}</a><a class="btn btn-line" href="/services">Our services</a>')}
'''
page("/studio", "Company", "Avodahsoft is a software company that designs and builds apps for iPhone, iPad, Android, Mac, Windows and the web, for clients and under its own name.", STUDIO, current="/studio")

# ---------------------------------------------------------------- contact
CONTACT = f'''
<section class="page-head">
  <div class="wrap">
    <p class="kicker reveal">Contact</p>
    <h1 class="words">Get <em>in touch.</em></h1>
    <p class="lead reveal" style="--i:2">New products, acquisitions, training or support: every enquiry reaches us directly and receives a considered reply, usually within one business day.</p>
  </div>
</section>
<section class="section flush-top">
  <div class="wrap split top">
    <div class="panel reveal">
      <form class="form" data-contact novalidate>
        <div class="row">
          <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" placeholder="Your name" autocomplete="name" required minlength="2"></div>
          <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" placeholder="you@company.com" autocomplete="email" required></div>
        </div>
        <div class="field"><label for="topic">Topic</label><select name="topic" id="topic"><option>New project</option><option>Acquisition enquiry</option><option>Training</option><option>Support · GigPal</option><option>Support · Kilojo</option><option>PaperSuite</option><option>Lector</option><option>Inner Room</option><option>Goldbill</option><option>Other</option></select></div>
        <div class="field"><label for="f-message">Message</label><textarea id="f-message" name="message" placeholder="For a project: the idea, the audience and the timeline. For support: the app and the device you are using." required minlength="10"></textarea></div>
        <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <div class="send"><button class="btn btn-dark" type="submit">Send message {ARR}</button><span class="status" role="status"></span></div>
        <p class="note">Or email <a href="mailto:{MAIL}">{MAIL}</a>. Your message is used only to reply to you.</p>
      </form>
    </div>
    <div class="topics" data-stagger>
      <div class="reveal"><h3>{I["build"]}Start a project</h3><p>Tell us about the idea, the audience and the timeline. A budget range helps us respond with a realistic proposal, and if we are not the right fit, we will say so.</p></div>
      <div class="reveal"><h3>{I["tag"]}Acquire an app</h3><p>Enquiries about acquiring one of our apps, in whole or in part, are welcome and handled confidentially.</p></div>
      <div class="reveal"><h3>{I["learn"]}Training</h3><p>Tell us your experience and what you want to build, and we will outline how training would work for you.</p></div>
      <div class="reveal"><h3>{I["mail"]}Product support</h3><p>Questions about GigPal, Kilojo, Lector, Inner Room, Goldbill or your account. Include the app and your device, and we will help you resolve it.</p></div>
    </div>
  </div>
</section>
<script>try{{var t=new URLSearchParams(location.search).get('topic');if(t){{t=t.toLowerCase();var s=document.getElementById('topic'),o=[].slice.call(s.options),m=o.find(function(x){{return x.text.toLowerCase()===t}})||o.find(function(x){{return x.text.toLowerCase().indexOf(t)>-1}});if(m)s.value=m.text}}}}catch(e){{}}</script>
'''
page("/contact", "Contact", "New projects, app acquisitions, training, and support for GigPal and Kilojo. Every enquiry receives a considered reply.", CONTACT, current="/contact")

# ---------------------------------------------------------------- legal helpers
def with_contents(body_html):
    """Gives each section heading an id and returns the body with a matching contents list."""
    tag = "h2" if "<h2>" in body_html else "h3"
    toc, used = [], set()

    def anchor(m):
        label = re.sub(r"<[^>]+>", "", m.group(1))
        slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"&[a-z]+;", "", label.lower())).strip("-") or "section"
        base, n = slug, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        toc.append(f'<a href="#{slug}">{label}</a>')
        return f'<{tag} id="{slug}">{m.group(1)}</{tag}>'

    body_html = re.sub(rf"<{tag}>(.*?)</{tag}>", anchor, body_html, flags=re.S)
    return body_html, "".join(toc)


DOCS = {"privacy": "Privacy policy", "terms": "Terms of use", "credits": "Credits and licences"}


def legal_page(path, app, kind, intro, body_html, image, terms=True, key=None, see=None):
    """`key` is the app's entry in APPS and its folder (the name lowercased unless given); `see` is the
    app's other documents to link, by default the other of its privacy policy and terms."""
    key = key or app.lower()
    heading = DOCS[kind]
    title = f"{app} {heading[0].lower()}{heading[1:]}"
    if see is None:
        see = [("terms" if kind == "privacy" else "privacy")] if terms else []
    links = "".join(f'<a class="btn btn-line" href="/{key}/{s}">{DOCS[s]} {ARR}</a>' for s in see)
    body_html, toc = with_contents(body_html)
    body = f'''
<section class="page-head">
  <div class="wrap">
    <p class="kicker reveal">{app} · Legal</p>
    <h1 class="words">{heading}</h1>
    <p class="lead reveal" style="--i:2">{intro}</p>
    <div class="doc-links reveal" style="--i:3">{links}<a class="btn btn-line" href="/{key}">About {app}</a></div>
  </div>
</section>
<section class="section flush-top">
  <div class="wrap doc">
    <nav class="toc" aria-label="On this page"><p>On this page</p>{toc}</nav>
    <div class="prose">{body_html}</div>
  </div>
</section>'''
    page(path, title, intro, body, image=APPS[key]["icon"], theme=f"t-{key}")


def kilojo_legal():
    src = (ROOT / "src" / "kilojo-legal.partial.html").read_text(encoding="utf-8")
    src = re.sub(r"</?mark>", "", src)
    def inner(section_id):
        start = src.index(f'<section id="{section_id}">')
        end = src.find("<section id=", start + 10)
        chunk = src[start: end if end > 0 else len(src)]
        chunk = chunk[chunk.index('<div class="stack prose">') + len('<div class="stack prose">'):]
        chunk = chunk[: chunk.rindex("</section>")]
        chunk = re.sub(r"(\s*</div>){2}\s*$", "", chunk)
        return chunk.replace('class="scroll-x"', 'style="overflow-x:auto"')
    return inner("privacy"), inner("terms")


kp, kt = kilojo_legal()
legal_page("/kilojo/privacy", "Kilojo", "privacy", "Kilojo is a food diary, so it holds things that are genuinely personal: what you eat, what you weigh, and photographs taken in your kitchen. This page says exactly what is held, where it goes and how to get rid of it.", kp, "/img/photos/night.jpg")
legal_page("/kilojo/terms", "Kilojo", "terms", "The short version: Kilojo counts, you stay in charge of the numbers, and it is not medical advice.", kt, "/img/photos/night.jpg")

GP_PRIVACY = f'''
<p class="meta">Last updated {UPDATED} &middot; GigPal for iPhone, iPad and web &middot; Operated by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> GigPal works without an account, and everything that analyses your music (key, tempo, beats, chords, sections) runs on your own device. If you sign in, we hold your email address and a copy of your library metadata so you can sync it. If you use stem separation, the song is uploaded over an encrypted connection, processed, returned to you and deleted from our servers. There is no advertising, no analytics SDK and no tracking, and you can delete your account and everything attached to it from inside the app.</div>

<h2>Who we are</h2>
<p>GigPal is made and operated by Avodahsoft, a software company based in Australia. You can reach us at <a href="mailto:{MAIL}">{MAIL}</a>. We are the data controller for the personal information described here.</p>

<h2>What GigPal stores on your device</h2>
<p>Your library lives on your device: the songs and recordings you add, the analysis results (key, tempo, beats, chords, sections and lyrics timing), any separated stems, your setlists (with their dates and the notes you add to songs), lyrics you save, the streaming links you play in Play Along, and your settings. This information stays on the device unless you sign in and sync, or unless you choose to share something. Saved lyrics, Play Along links, setlist dates and song notes are never uploaded. Deleting a song in the app deletes it and its stems from the device.</p>

<h2>Information we collect when you sign in</h2>
<p>An account is optional. Without one, GigPal does not send us any personal information. If you create an account (by email and password) we store:</p>
<ul>
  <li><b>Account details:</b> your email address, a random account identifier, a display name if you give one, the dates you signed up and last signed in, and a random one-time key used only to let your phone notice that you have confirmed your email.</li>
  <li><b>Library metadata for sync:</b> song titles, artists, keys, tempos, chord, lyrics and section data, setlists (names, notes and running order) and practice settings such as key and speed changes, so your library can be restored on another device. Audio files and recordings are not uploaded for sync. Songs and setlists you delete are removed from sync and marked deleted on our servers; they are erased completely when you delete your account.</li>
  <li><b>Separation usage:</b> how many stem separations each account has run per day, kept for two days to apply the daily fair-use limit. We do not keep the audio.</li>
</ul>
<p>Accounts and synced data are hosted on Supabase infrastructure, protected by per-user access rules so that one account can never read another&rsquo;s data.</p>

<h2>Account emails</h2>
<p>Confirmation, change-of-address and password-reset emails are sent through Resend. Their links open GigPal, or on another device a page on avodahsoft.com that confirms your address when you tap its button. That page sets no cookies and keeps nothing once you close it.</p>

<h2>Stem separation</h2>
<p>When you ask GigPal to separate a song, the audio file is uploaded over HTTPS to our separation service, processed with an open-source source-separation model (Demucs), and the resulting stems are returned to your device. The uploaded file is deleted as soon as processing ends; the stems are deleted once your device has downloaded them, and in any case within 24 hours. We do not listen to, analyse for other purposes, or train models on your audio. Stem separation requires a signed-in account so that we can apply fair-use limits.</p>

<h2>Third-party services you choose to use</h2>
<ul>
  <li><b>Lyrics.</b> When you search for lyrics, the song title and artist you type are sent to LRCLIB (lrclib.net), an open lyrics database. No account information is included.</li>
  <li><b>Google search.</b> &ldquo;Search on Google&rdquo; opens Google in an in-app Safari window. What you search there is between you and Google, under Google&rsquo;s privacy policy; GigPal does not read or collect that page. Lyrics you copy from it and paste into GigPal stay on your device.</li>
  <li><b>Play Along.</b> When you play a YouTube, Spotify, Apple Music or SoundCloud link, it plays inside that service&rsquo;s own embedded player, and GigPal asks the service for the title of the link (its public &ldquo;oEmbed&rdquo; lookup). Those services may set cookies or collect data under their own privacy policies. GigPal does not download, record or store their content.</li>
</ul>

<h2>App updates</h2>
<p>When it starts, GigPal checks Expo&rsquo;s update service for fixes to the app and downloads them. The check includes the app&rsquo;s version and platform; like any web request it reveals your IP address to Expo. It contains no account details or personal information.</p>

<h2>Device permissions</h2>
<ul>
  <li><b>Microphone</b> is used only while the tuner, live chords or recorder screens are open, and stops when you leave them or the app goes to the background. Audio from the microphone is processed on the device and is not sent anywhere unless you separate a recording you made.</li>
  <li><b>Photo library and files</b> are accessed only when you choose a video, an audio file or a profile picture, and only for the item you pick.</li>
  <li><b>Notifications:</b> GigPal does not send notifications. Practice reminders from earlier versions have been retired, and any still scheduled on your device are cancelled.</li>
</ul>

<h2>Purchases</h2>
<p>GigPal is free and contains no in-app purchases. If we add a GigPal Pro subscription in a future update it will be sold through Apple, Apple will process the payment, we will never see your card details, and this policy will be updated before it goes live.</p>

<h2>What we do not do</h2>
<ul>
  <li>No advertising, no advertising identifiers.</li>
  <li>No analytics or tracking SDKs. We do not track you across apps or websites.</li>
  <li>No selling, renting or sharing of personal information with data brokers.</li>
</ul>

<h2>Service providers</h2>
<table><tr><th>Provider</th><th>Purpose</th><th>Data involved</th></tr>
<tr><td>Supabase</td><td>Accounts and database</td><td>Email, account id, synced library metadata</td></tr>
<tr><td>Our separation service (Fly.io hosting)</td><td>Stem separation</td><td>Uploaded audio, temporarily; daily usage counts</td></tr>
<tr><td>Resend</td><td>Account emails (confirmation, change of address, password reset)</td><td>Email address</td></tr>
<tr><td>Cloudflare</td><td>Hosting avodahsoft.com, including the email confirmation page</td><td>Standard web request data</td></tr>
<tr><td>Expo</td><td>App updates</td><td>App version and platform, IP address</td></tr>
<tr><td>Apple</td><td>App distribution</td><td>Handled under Apple&rsquo;s privacy policy</td></tr>
<tr><td>LRCLIB</td><td>Lyrics lookups</td><td>Search terms only</td></tr>
<tr><td>YouTube, Spotify, Apple Music, SoundCloud, Google</td><td>Only when you use Play Along or Search on Google</td><td>Under each service&rsquo;s own privacy policy</td></tr></table>
<p>These providers may process data in the United States and other countries. We choose providers that commit to industry-standard security and data-protection terms.</p>

<h2>Retention and deletion</h2>
<p>You can delete songs, recordings, stems, saved lyrics and Play Along links at any time on the device. You can delete your account from the Profile screen inside the app; this removes your account, synced library data and separation history from our servers, normally immediately and in all cases within 30 days. Uploaded audio for separation is deleted within 24 hours as described above. If you would rather email us to request deletion or a copy of your data, write to <a href="mailto:{MAIL}">{MAIL}</a>.</p>

<h2>Security</h2>
<p>All traffic between the app and our services is encrypted with HTTPS. Your sign-in session is kept in the app&rsquo;s private storage on your device, which other apps cannot read. Database access is restricted with row-level security so that requests are always scoped to the signed-in account, and email links can only sign a phone into the account it asked for. No system is perfectly secure, and we will notify affected users if we become aware of a breach involving their personal information.</p>

<h2>Children</h2>
<p>GigPal is not directed at children under 13 and we do not knowingly collect personal information from them. If you believe a child has created an account, contact us and we will delete it.</p>

<h2>Your rights</h2>
<p>Depending on where you live you may have rights to access, correct, export or delete your personal information, or to object to certain processing. Australian users are covered by the Privacy Act 1988; users in the EU and UK by the GDPR. Most of these rights can be exercised directly in the app; for anything else, email us and we will respond within 30 days.</p>

<h2>Changes</h2>
<p>If this policy changes in a way that matters, we will update the date at the top and tell you inside the app before the change takes effect.</p>
<p><b>Contact:</b> <a href="mailto:{MAIL}">{MAIL}</a></p>
'''
legal_page("/gigpal/privacy", "GigPal", "privacy", "GigPal analyses your music on your own device, works without an account, and never shows ads or tracks you. This page explains the little we do hold, and how to delete it.", GP_PRIVACY, "/img/photos/concert.jpg")

GP_TERMS = f'''
<p class="meta">Last updated {UPDATED} &middot; GigPal for iPhone, iPad and web &middot; Operated by Avodahsoft, Australia</p>
<p>These terms are an agreement between you and Avodahsoft (&ldquo;we&rdquo;, &ldquo;us&rdquo;) covering the GigPal app and the services behind it. By using GigPal you agree to them. If you do not agree, please do not use the app.</p>

<h2>What GigPal is</h2>
<p>GigPal is a practice tool for musicians. It analyses songs you add for key, tempo, chords and structure, lets you change speed and pitch, provides a metronome, tuner, sampled piano with chord keys and a synth pad, recorder, chord finder, sol-fa tools, vocal warm-ups, a lyrics finder, Play Along for streaming links and setlists, and separates songs into stems in the cloud.</p>

<h2>Your music and your responsibility</h2>
<ul>
  <li>You keep all rights to the recordings, songs and other content you add to GigPal. We only use them to provide the service to you.</li>
  <li>You must only import, upload or separate music that you own or have permission to use for this purpose: your own recordings and demos, tracks you have lawfully acquired for personal practice, and material released under licences that allow it. You are responsible for complying with copyright law in your country.</li>
  <li>Stems and other outputs are for your personal practice, study and performance preparation. Do not redistribute, sell or publish separated stems of music you do not own the rights to.</li>
  <li>We may suspend or terminate accounts that misuse the service, including abusive volumes of uploads or clear copyright infringement.</li>
</ul>

<h2>Accounts</h2>
<p>An account is optional for most of GigPal and required for sync and stem separation. Keep your credentials private; you are responsible for activity under your account. You can delete your account at any time from the Profile screen.</p>

<h2>Stem separation and future paid features</h2>
<ul>
  <li>Cloud stem separation is currently free and subject to fair-use limits shown in the app (three songs a day per account, each up to 12 minutes long) so that the service stays fast for everyone. A separation that fails or is cancelled after it starts may still count towards the day&rsquo;s limit. We may adjust limits and features over time.</li>
  <li>If we introduce a paid GigPal Pro plan it will be an auto-renewing subscription purchased through Apple&rsquo;s App Store. Prices will be shown in the app before you buy, renewals and refunds will be handled by Apple under its policies, and these terms will be updated before it launches. Your statutory rights are not affected.</li>
</ul>

<h2>Acceptable use</h2>
<p>Do not attempt to reverse engineer, bypass limits, disrupt or overload the service, access another user&rsquo;s data, or use GigPal for anything unlawful. Automated or bulk use of the separation service is not permitted without our written agreement.</p>

<h2>Third-party services and lyrics</h2>
<p>GigPal can play YouTube, Spotify, Apple Music and SoundCloud links in those services&rsquo; own embedded players, look up lyrics from LRCLIB, and open Google search in an in-app browser. Those services are governed by their own terms, and we do not control their availability or content. GigPal does not download, record or store third-party streamed content. Lyrics you save or paste into GigPal are kept on your device for your personal practice; song lyrics are usually protected by copyright, so do not republish them.</p>

<h2>Accuracy and safety</h2>
<ul>
  <li>Detected keys, tempos, chords, sections and tuner readings are estimates produced by signal analysis. They are usually right and sometimes wrong. Check them with your ears before you rely on them in a performance.</li>
  <li>Protect your hearing: keep playback and headphone volumes at safe levels, especially when using the metronome or looping loud passages.</li>
</ul>

<h2>Availability, updates and changes</h2>
<p>We aim to keep the cloud services running but cannot promise uninterrupted availability. GigPal may download fixes and improvements automatically when it starts. We may change, suspend or discontinue features, and we may update these terms. When a change is significant we will tell you in the app; continuing to use GigPal after that means you accept the updated terms.</p>

<h2>Disclaimer and liability</h2>
<p>GigPal is provided &ldquo;as is&rdquo; to the extent permitted by law. Nothing in these terms excludes rights you have under the Australian Consumer Law or any other consumer protection law that cannot be excluded. Subject to those rights, we are not liable for indirect or consequential loss, and our total liability to you in connection with GigPal is limited to the amount you paid us for the service in the 12 months before the claim arose.</p>

<h2>Termination</h2>
<p>You can stop using GigPal and delete your account at any time. We may suspend or close accounts that breach these terms. On termination your access to the cloud services ends; content stored on your device remains yours.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of Australia, without limiting any mandatory consumer protection you have where you live.</p>
<p><b>Contact:</b> <a href="mailto:{MAIL}">{MAIL}</a></p>
'''
legal_page("/gigpal/terms", "GigPal", "terms", "The short version: your music stays yours, only add music you have the right to use, and cloud stem separation is free with a daily fair-use limit.", GP_TERMS, "/img/photos/concert.jpg")


# ---------------------------------------------------------------- papersuite legal
PAPERSUITE_UPDATED = "7 October 2026"

KP_PRIVACY = f'''
<p class="meta">Last updated {PAPERSUITE_UPDATED} &middot; PaperSuite for iPhone &middot; Operated by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> PaperSuite works without an account, and your notes, PDFs, scans, signatures, photos, reminders and habits are kept on your iPhone. If you choose to sign in with Apple, the text of your notes and your habits are synced to your account so they are backed up and on your other devices; photos and PDFs stay on the phone. If you use Ask AI or the writing tools, the text needed for that request is sent to our server and to Anthropic to produce the answer. We do not keep it, and Anthropic keeps it only briefly for abuse monitoring. There is no advertising, no analytics and no tracking, and you can delete your account and everything synced with it from inside the app.</div>

<h2>Who we are</h2>
<p>PaperSuite is made and operated by Avodahsoft, a software company based in Australia. You can reach us at <a href="mailto:{MAIL}">{MAIL}</a>. We are the data controller for the personal information described here.</p>

<h2>What PaperSuite keeps on your device</h2>
<p>Your notes and folders, reminders, habits and their history, diary entries, PDFs you scan, import or save, signatures you draw, photos you attach to notes and your settings are stored in the app&rsquo;s own storage on your iPhone. iOS encrypts that storage whenever the phone is locked. Unless you sign in, none of it leaves the device, except in iPhone backups (iCloud or a computer) that you control.</p>
<p><b>Locked notes</b> open with Face ID, Touch ID or your passcode through iOS. PaperSuite never receives biometric data. A lock hides a note inside PaperSuite; it is not separate encryption, and a locked note is kept out of exports, search previews, notifications and Ask AI.</p>

<h2>If you sign in</h2>
<p>An account is optional and uses Sign in with Apple. When you sign in we store:</p>
<ul>
  <li><b>Account details:</b> the email address Apple shares with us (which can be Apple&rsquo;s private relay address if you choose to hide yours), your name if you share it or have set one in PaperSuite, an emoji avatar if you choose one, and a random account identifier. A profile photo you choose stays on your device and is not uploaded.</li>
  <li><b>What syncs:</b> the text of your notes (title, body, folder, colour, icon, pin and lock status, dates), your habits, completions and diary entries, and your settings, so they are backed up and available on your other devices.</li>
  <li><b>What does not sync:</b> photos, scans, PDFs and signatures stay on the device. Reminder alerts are scheduled on each device.</li>
</ul>
<p>When you first sign in, what you wrote on the phone before signing in joins your account. Accounts and synced data are held by our database provider, Supabase, on servers in South Korea, protected by per-account access rules so that one account can never read another&rsquo;s data.</p>

<h2>Ask AI and the writing tools</h2>
<p>These features are optional and part of PaperSuite Pro. When you use one, the text needed for that request is sent over HTTPS to our server and from there to Anthropic, whose Claude model writes the answer. For a question, that is the question, up to 12 of your notes (the ones most relevant to it, or your most recent), the names and daily targets of your habits, and the last few questions and answers of the conversation. For the writing tools, it is the note you are working in, any words you selected in it, and your instruction. Ask never includes locked notes; the writing tools send a locked note only when you have opened it and ask them to. The pictures in your notes are never included. The first time you use one of these features, PaperSuite asks your permission before anything is sent, and you can withdraw it at any time in Profile (&ldquo;Allow Ask AI&rdquo;). To count requests against your monthly allowance, our server records how many requests an identifier made each day; that identifier is a random one the app creates for you, or your account if you have signed in. So that one subscription cannot be used to get around the allowance, the server also keeps a daily count for each subscription, identified by the store, the product and the date it was first bought; that count is not linked to an account. We do not store the content of your requests or the answers. Anthropic processes them under its commercial terms, which do not allow it to train models on them, and keeps them only briefly for abuse monitoring.</p>
<p>AI answers can be wrong. PaperSuite never applies one to your notes by itself: it is shown to you first, and nothing changes until you choose.</p>

<h2>PaperSuite Pro and purchases</h2>
<p>PaperSuite Pro is an auto-renewing subscription sold through Apple. Apple processes the payment and we never see your card details. We use RevenueCat to confirm whether a subscription is active: it receives your purchase records from Apple and the app&rsquo;s random identifier, and tells our server whether Pro is active.</p>

<h2>App updates</h2>
<p>When it starts, PaperSuite checks Expo&rsquo;s update service for fixes and downloads them. The check includes the app&rsquo;s version and platform and, like any web request, your IP address. It contains no account details or note content. Updates are signed, and the app refuses one that is not.</p>

<h2>Device permissions</h2>
<ul>
  <li><b>Camera:</b> to scan documents, to read the text on a page into a note (Scan text), and to take photos, only when you choose to. Scan text recognises the words on your iPhone; the page is not sent anywhere and is deleted once read.</li>
  <li><b>Photos:</b> to add pictures to a note or turn them into a PDF, only the ones you pick.</li>
  <li><b>Notifications:</b> for the reminders you set. They are scheduled on your device; a locked note&rsquo;s reminder shows only &ldquo;Note&rdquo;.</li>
  <li><b>Face ID or Touch ID:</b> to open notes you have locked.</li>
</ul>
<p>PaperSuite does not use the microphone or your location.</p>

<h2>What we do not do</h2>
<ul>
  <li>No advertising, no advertising identifiers.</li>
  <li>No analytics or tracking SDKs. We do not track you across apps or websites.</li>
  <li>No selling, renting or sharing of personal information with data brokers.</li>
  <li>We do not use your notes to train AI models, and neither does Anthropic.</li>
</ul>

<h2>Service providers</h2>
<table><tr><th>Provider</th><th>Purpose</th><th>Data involved</th></tr>
<tr><td>Supabase</td><td>Accounts, sync and the server behind Ask AI</td><td>Account details, synced notes and habits, daily AI request counts per identifier and per subscription</td></tr>
<tr><td>Anthropic</td><td>AI answers and writing help</td><td>The text of each request, briefly</td></tr>
<tr><td>Apple</td><td>Sign in with Apple, App Store distribution and payments</td><td>Handled under Apple&rsquo;s privacy policy</td></tr>
<tr><td>RevenueCat</td><td>Subscription status</td><td>Purchase records and a random identifier</td></tr>
<tr><td>Expo</td><td>App updates</td><td>App version and platform, IP address</td></tr>
<tr><td>Cloudflare</td><td>Hosting avodahsoft.com</td><td>Standard web request data; no app data</td></tr></table>
<p>These providers may process data in the United States, South Korea and other countries. We choose providers that commit to industry-standard security and data-protection terms.</p>

<h2>Retention and deletion</h2>
<p>Notes go to Recently Deleted and are removed after 30 days, or straight away if you empty it. You can delete your account from the Profile screen; this permanently removes your account and everything synced with it from our servers at once. If you signed in with Apple, it also revokes PaperSuite&rsquo;s access to your Apple ID, and it asks RevenueCat to delete its record of your identifier. The daily per-subscription AI counts described above, which are not linked to an account, are kept so that deleting an account cannot reset the allowance. Deleting your account does not cancel a PaperSuite Pro subscription: cancel it in your iPhone&rsquo;s Settings, under your name and Subscriptions. What is on the phone is removed when you delete the app; export your notes first if you want a copy. To ask for deletion or a copy of your data by email, write to <a href="mailto:{MAIL}">{MAIL}</a>.</p>

<h2>Security</h2>
<p>All traffic between the app and our services is encrypted with HTTPS. Your sign-in session is kept in the iPhone&rsquo;s keychain, on that device only. Database access is restricted with row-level security so that every request is limited to the signed-in account, and the keys to the AI service never leave our server. No system is perfectly secure, and we will notify affected users if we become aware of a breach involving their personal information.</p>

<h2>Children</h2>
<p>PaperSuite is not directed at children under 13 and we do not knowingly collect personal information from them. If you believe a child has created an account, contact us and we will delete it.</p>

<h2>Your rights</h2>
<p>Depending on where you live you may have rights to access, correct, export or delete your personal information, or to object to certain processing. Australian users are covered by the Privacy Act 1988; users in the EU and UK by the GDPR. Most of these rights can be exercised directly in the app; for anything else, email us and we will respond within 30 days.</p>

<h2>Changes</h2>
<p>If this policy changes in a way that matters, we will update the date at the top and tell you inside the app before the change takes effect.</p>
<p><b>Contact:</b> <a href="mailto:{MAIL}">{MAIL}</a></p>
'''
legal_page("/papersuite/privacy", "PaperSuite", "privacy", "PaperSuite holds your notes, documents and habits, so this page says plainly what stays on your iPhone, what leaves it when you choose, and how to delete it.", KP_PRIVACY, "/img/photos/night.jpg")

LECTOR_UPDATED = "20 October 2026"
LECTOR_PRIVACY = f"""
<p class="meta">Last updated {LECTOR_UPDATED} &middot; Lector for Mac and Windows &middot; Made by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> Lector runs on your computer. The sermon is recognised there and never leaves it; your church&rsquo;s songs, slides, media and orders of service live in Lector&rsquo;s folder and in the backups it makes. There is no account, no advertising and no tracking. A few things do go out, each only for something you use: an online Bible, the optional sermon write-up, updates and the speech model. This page says exactly what, and why.</div>

<h2>What stays on your computer</h2>
<ul>
  <li><b>What the microphone hears.</b> Speech is recognised on your computer. The sound never leaves it, and the words heard are kept only in memory for the current service.</li>
  <li><b>Your church&rsquo;s work:</b> songs, slides, media, themes, orders of service, settings and sermon notes. They live in Lector&rsquo;s folder on your computer, and in the backups Lector makes into Documents &rsaquo; Lector Backups or a folder you choose. Something you delete waits in Recently deleted for 30 days, on your computer, in case you want it back.</li>
  <li><b>A small log of problems</b> (something that would not save, a backup that failed), kept in Lector&rsquo;s folder so a problem can be found later. It never holds a key or anything said.</li>
  <li>There is <b>no account and no sign-in</b>, no advertising, and no tracking or analytics.</li>
</ul>

<h2>What leaves your computer, and only for what you use</h2>
<ul>
  <li><b>Online Bibles (NIV, ESV and others).</b> When you show a translation Lector does not hold, it asks for that passage through Lector&rsquo;s online service, which passes the request to YouVersion or to the ESV API. Each request carries the reference, a random install number Lector made up when it was first opened, and Lector&rsquo;s version. The service counts requests per install and per network address each day, to keep within the providers&rsquo; limits; the address is scrambled with the day, so it cannot be read back, and each day&rsquo;s counts are deleted after a few days. No scripture text and nothing about you is kept.</li>
  <li><b>API.Bible, with your church&rsquo;s own key.</b> If you add an API.Bible key, Lector asks API.Bible directly. As API.Bible requires, each passage shown is reported to its usage system with a random device number and a session number. Nothing else is sent.</li>
  <li><b>The sermon write-up, only if you turn on &ldquo;Online summaries&rdquo;</b> (off unless you turn it on). The day&rsquo;s sermon transcript is then sent through Lector&rsquo;s online service to Google&rsquo;s Gemini (or Anthropic&rsquo;s Claude) to write the summary. Google&rsquo;s free tier may use what it receives to improve its products; the switch says so. Leave it off and nothing said leaves the computer.</li>
  <li><b>Updates, the speech model and the service&rsquo;s status.</b> Lector checks for updates, downloads its speech model the first time it runs from Avodahsoft&rsquo;s download server, and asks Lector&rsquo;s online service about once an hour whether the online Bibles are available. These requests carry no information about you or your church.</li>
  <li><b>Phones, iPads and streaming apps on your network.</b> If you turn on the web link, Lector serves its screens, stage display and remote to devices on your own network. Nothing goes to the internet; the remote needs a PIN.</li>
  <li><b>Sharing.</b> Lector shares something only when you press Share or Export, and only to where you choose.</li>
</ul>

<h2>Children</h2>
<p>Lector is a tool for churches and their media teams. It is not directed at children and collects no personal information about anyone.</p>

<h2>Your choices</h2>
<ul>
  <li>Leave online Bibles unused and Lector works offline with the King James Version, the American Standard Version, the Berean Standard Bible and the World English Bible.</li>
  <li>Leave &ldquo;Online summaries&rdquo; off.</li>
  <li>Delete Lector&rsquo;s folder, and its backups, to remove everything it kept.</li>
</ul>

<h2>Changes and contact</h2>
<p>If this page changes, the date at the top changes with it. Questions go to <a href="mailto:{MAIL}">{MAIL}</a>.</p>
"""
legal_page("/lector/privacy", "Lector", "privacy", "Lector runs on your computer and keeps the sermon there. This page says what stays on the computer, what leaves it only for what you use, and how to remove everything it kept.", LECTOR_PRIVACY, "/img/photos/night.jpg", terms=False)

# ---------------------------------------------------------------- inner room legal
# Every statement below is read from the app (~/Desktop/InnerRoom, checked 2026-11-20 against version 1.1, build 13) and its search Worker
# (server/secretplace-api): change this page when either changes what it sends or keeps.
INNERROOM_UPDATED = "20 November 2026"
SP_PRIVACY = f"""
<p class="meta">Last updated {INNERROOM_UPDATED} &middot; Inner Room for iPhone and Android &middot; Made by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> Inner Room keeps what you write on your phone and, on iPhone, in a daily copy in your own iCloud Drive. There is no account, no advertising, no analytics and no tracking, and Avodahsoft never receives your notes, prayers or anything else you keep in the app. Some features use the internet: online Bibles, recorded readings and music, books and commentaries you download, sermons, podcasts, a YouTube search, a photo search for verse pictures and the natural voice for declarations. They ask only for what they need, and nothing they send identifies you. Only the YouTube search and the photo search keep anything on Avodahsoft&rsquo;s servers, and what they keep is never linked to you. This page says what each feature sends, to whom, and how long anything is kept.</div>

<h2>Who we are</h2>
<p>Inner Room is made by Avodahsoft, a software company based in Australia. Questions about this policy, or about your privacy in the app, go to <a href="mailto:{SUPPORT}">{SUPPORT}</a>.</p>

<h2>What stays on your phone</h2>
<ul>
  <li><b>Everything you write and keep.</b> Notes and journal entries, what you write in a quiet time, prayers and answered prayers, declarations, fasts, highlights, bookmarks, reading plans, the verses you are memorising, saved sermons, songs and podcasts with your notes and where you stopped, reminders, alarms and settings. They are kept in the app&rsquo;s own storage on your phone.</li>
  <li><b>Your first name and picture,</b> if you give them, for the greeting each day. A picture is one you choose from your photos.</li>
  <li><b>Voice notes.</b> The microphone is used only while you record a voice note, after you press record. The recording is saved as a file on your phone, and the app never uploads it.</li>
  <li><b>Verse pictures.</b> A photo you choose for a verse picture, from your own photos or from a photo search, is copied into the app on your phone, and only the last one is kept.</li>
  <li><b>Songs from Files.</b> A song you add from Files is copied into the app&rsquo;s own folder on your phone and plays from there. It is never uploaded.</li>
  <li><b>The Bibles and the study.</b> The four built-in Bibles, the Hebrew, Aramaic and Greek words, the cross-references and Spurgeon&rsquo;s Morning and Evening are part of the app and work without the internet. When a declaration is read aloud, the reading happens on your phone: on iPhone with iOS 18 or later by the natural voice, once you have downloaded it (see below), and otherwise by the phone&rsquo;s own voice. What is read is never sent anywhere.</li>
  <li><b>Recently deleted.</b> Something you delete waits in Recently deleted for 30 days, on your phone, in case you want it back, and is then removed.</li>
</ul>
<p>There is no account and no sign-in. Copies of what you write go only to your own iCloud or Google account, as Backups explains. Nothing you write ever reaches Avodahsoft, and nothing kept on our servers is linked to you.</p>

<h2>What leaves your phone</h2>
<p>Every request made over the internet carries your phone&rsquo;s network address, as it does for any app or website. Beyond that, each feature sends only what is listed here.</p>
<ul>
  <li><b>Online Bibles.</b> When the app opens, it asks YouVersion which translations it may show. When you read, search or compare in a translation that is not built in, it asks YouVersion for the passage, or Tyndale House Publishers for the New Living Translation, along with the chapters either side so the page turns at once. These requests carry the translation and the passage, and nothing about you. The text is held in the app&rsquo;s memory for up to 12 hours and is never saved on the phone.</li>
  <li><b>Recorded readings and music.</b> The recorded Bible readings, the music under them and in Meditation, and the books read aloud by LibriVox volunteers come from Avodahsoft&rsquo;s own audio server, which runs on Cloudflare. A request names only the recording it wants. Once you press play, the app fetches the next chapter or track ahead of time so it plays without a gap. What you play is kept in a cache on your phone, up to about 300 MB, so it plays again without the internet; the least recently played go first, and the phone may clear the cache when it needs space. The cache is not part of your backups. Avodahsoft keeps no record of who listens to what.</li>
  <li><b>Books and commentaries.</b> When you open the Bookshelf, the app fetches the list of books from Avodahsoft&rsquo;s server, and the first time you search for more books it fetches an index of Project Gutenberg&rsquo;s books. A book or commentary is downloaded only when you choose to get it, from our server or, for a book found through Project Gutenberg, from gutenberg.org. These requests name only the book.</li>
  <li><b>YouTube search.</b> This is the one feature that keeps anything on Avodahsoft&rsquo;s servers. When you search YouTube, the words you type go to Inner Room&rsquo;s own search service, which Avodahsoft runs on Cloudflare. It asks YouTube and sends the results back. With the words goes a random install number that the app made up on your phone. It is not Apple&rsquo;s or Google&rsquo;s device identifier, and it is not linked to you or to anything else. To give each phone a fair share of the day&rsquo;s searches, the service keeps two daily counts of searches: one beside that install number, and one beside a scrambled form (a hash) of the network address the search came from. Both counts are deleted after seven days. It also keeps each search&rsquo;s words with its results for six hours, without the install number or the address, so the same search can be answered again without asking YouTube; after six hours they are deleted. The same service finds YouTube playlists and the videos in a playlist, and, so a video can play on to the next, other videos from the same channel. These requests carry the playlist or video asked about and the install number, are counted in the same way apart from searches, and their answers are kept for six hours, without the install number or the address. The service keeps no log of searches.</li>
  <li><b>Photo search.</b> When you search for a photo for a verse picture, the words you type go to the same search service, which asks Pixabay and sends the results back. With the words goes the random install number. The service keeps daily counts of photo searches beside that number and beside a hash of the network address, deleted after seven days, and counts the hash for one minute to slow down misuse. It keeps the words with Pixabay&rsquo;s results for 24 hours, as Pixabay asks, without the install number or the address; then they are deleted. The pictures in the results load from Pixabay, and a photo you choose is downloaded from Pixabay to your phone.</li>
  <li><b>The natural voice.</b> On iPhone with iOS 18 or later, Declarations offers a natural voice to read them aloud. If you choose to download it, the app fetches the voice once, about 131 MB, from GitHub, where its makers publish it, and checks the file before using it. The request names only the voice file. After that the voice runs on your phone, and nothing it reads leaves it.</li>
  <li><b>YouTube videos.</b> When you paste a YouTube link, the app asks YouTube for the video&rsquo;s title and channel. YouTube allows these details to be kept for 30 days, so about every 25 days the app asks YouTube again about each video you have saved, one at a time, straight from your phone and not through Avodahsoft&rsquo;s servers. Each request carries only the video&rsquo;s link. The app updates the title, channel and picture with the answer, and a video YouTube no longer shows is marked as unavailable. Pictures of videos load from YouTube&rsquo;s image server wherever a video is shown. Videos play in YouTube&rsquo;s own embedded player, in its privacy-enhanced mode (youtube-nocookie.com), and only while the app is on screen. While a video is open, YouTube receives what any embedded player sends it, such as your network address and the language of your phone for captions, and it may keep its own storage inside the player, under Google&rsquo;s privacy policy.</li>
  <li><b>Podcasts and audio links.</b> A podcast search sends the words you type to Apple&rsquo;s podcast directory as you type them. The pictures of the suggested podcasts load from their publishers when you open Podcasts. A show&rsquo;s feed and episodes load straight from where the podcast is published, as in any podcast app, and an audio link you add plays from where it is published. Podcast episodes are not kept on the phone.</li>
  <li><b>Sharing and exporting.</b> A verse picture, a prayer card, a note, a voice note or an exported backup file leaves the phone only when you share or export it, and only to where you choose. The copies that go to your own iCloud or Google account by themselves are described under Backups.</li>
</ul>

<h2>YouTube API Services</h2>
<p>Inner Room uses YouTube API Services to search YouTube and to show a video&rsquo;s details, and its videos play in YouTube&rsquo;s own embedded player. By using Inner Room&rsquo;s YouTube features you agree to be bound by the <a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a>. What Google collects through YouTube, including inside the player, is covered by the <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a>.</p>
<p>Inner Room has no Google sign-in. It never asks for your Google account and receives nothing from it. The YouTube features are optional, and the rest of the app works without them.</p>
<ul>
  <li><b>What Inner Room keeps.</b> On your phone: the videos you save, with your notes and where you stopped, and their title, channel and picture from YouTube, asked for again about every 25 days so none is older than 30 days. On Avodahsoft&rsquo;s search service: the words of a search with its results, and the playlist or video asked about with the answer, for six hours, and the daily counts described under YouTube search above.</li>
  <li><b>How to remove it.</b> Delete a saved video in the app and its details are removed from your phone, as for anything you delete (see Recently deleted above). Searches kept on Inner Room&rsquo;s server are deleted by themselves after six hours, and the daily counts after seven days. You do not need to do anything, and there is nothing linked to you to delete.</li>
</ul>

<h2>Backups</h2>
<ul>
  <li><b>Every day.</b> When something has changed, the app writes a copy of what you made into its own folder on the phone, keeping the three most recent and one made before any restore. You can turn the daily copy off in More &rsaquo; Backup. Daily copies leave out voice notes.</li>
  <li><b>iCloud Drive, on iPhone.</b> This is on by default. While iCloud Drive is on, each daily copy also goes to your own iCloud Drive, in Files &rsaquo; iCloud Drive &rsaquo; Inner Room. It holds what the daily copy holds: everything you made, without voice notes. The three newest copies from each device are kept there, each named for the device that made it. To stop it, turn the switch off in More &rsaquo; Backup. That stops new copies. Copies already there stay, even if you delete the app, and are removed only in Files. They are under your Apple account, and Avodahsoft never sees them. Android has no iCloud Drive, so this does not happen on Android.</li>
  <li><b>Your phone&rsquo;s own backup.</b> On iPhone, the app&rsquo;s storage goes into your iCloud backup with the rest of the phone: what you made, voice notes, downloaded books, the daily copies and the random install number. On Android, what you made and the daily copies go into your Google backup, and voice notes move only when you transfer straight to a new phone. These backups are under your account and its protection, and Avodahsoft never sees them.</li>
  <li><b>Export.</b> You can export everything, voice notes included, to one file and keep it wherever you choose. The file is not encrypted, so keep it somewhere private.</li>
</ul>

<h2>Permissions</h2>
<ul>
  <li><b>Microphone.</b> Only to record a voice note, while you record it.</li>
  <li><b>Photos.</b> Only the photo you pick, through the phone&rsquo;s own picker, for your picture or a verse picture. The app does not see the rest of your library.</li>
  <li><b>Notifications.</b> For the reminders you set. They are scheduled on your phone, and nothing is sent to them from a server. A verse reminder shows the verse on your lock screen unless you choose the discreet wording.</li>
  <li><b>Alarms.</b> On iPhone with iOS 26 or later, the prayer alarms you set ring through the phone&rsquo;s own alarm system.</li>
  <li><b>Face ID, Touch ID or passcode.</b> To open the app when you turn on the lock. Your phone does the check, and Inner Room never receives biometric data. The lock keeps the app closed to others; it does not encrypt what is stored, and a locked note is hidden, not encrypted.</li>
</ul>
<p>Inner Room does not use your location, contacts or camera.</p>

<h2>What we do not do</h2>
<ul>
  <li>No advertising and no advertising identifiers. Podcasts and videos come from their publishers and may carry their own ads.</li>
  <li>No analytics, crash reporting or tracking of any kind, in the app or across other apps and websites.</li>
  <li>No account, and no profile of you.</li>
  <li>No selling, renting or sharing of personal information.</li>
</ul>

<h2>Service providers</h2>
<table><tr><th>Provider</th><th>Used for</th><th>What it receives</th></tr>
<tr><td>Cloudflare</td><td>Running Avodahsoft&rsquo;s audio server, book downloads and search service (YouTube and photos)</td><td>The recording, book or search asked for, the random install number with a search, and the network address</td></tr>
<tr><td>Google (YouTube)</td><td>Search results, video details, pictures and the player</td><td>The search words from our service, never from your phone; the video&rsquo;s link, your network address and your phone&rsquo;s language when you add or watch a video</td></tr>
<tr><td>YouVersion</td><td>Online Bibles</td><td>The translation and passage, and the network address</td></tr>
<tr><td>Tyndale House Publishers</td><td>The New Living Translation</td><td>The passage, and the network address</td></tr>
<tr><td>Pixabay</td><td>Photo search for verse pictures</td><td>The search words from our service, never from your phone; the network address when the pictures and a chosen photo load</td></tr>
<tr><td>GitHub</td><td>The one-time download of the natural voice</td><td>The voice file, and the network address</td></tr>
<tr><td>Project Gutenberg</td><td>Books you choose to get from its library</td><td>The book, and the network address</td></tr>
<tr><td>Apple</td><td>Podcast search, the App Store and your own iCloud</td><td>The words typed in a podcast search; App Store distribution under Apple&rsquo;s privacy policy; your phone&rsquo;s backup and the daily copy, under your own Apple account</td></tr>
<tr><td>Google Play</td><td>Distribution on Android</td><td>Under Google&rsquo;s privacy policy</td></tr>
<tr><td>Podcast publishers</td><td>Feeds, pictures and episodes</td><td>The network address, as with any podcast app</td></tr></table>
<p>Avodahsoft shares nothing with anyone beyond what is listed here. Cloudflare handles the requests to our servers only to run them for us, and protects them as this policy does. The other providers receive requests straight from your phone when you use their feature, and handle them under their own privacy policies. These providers may handle requests in the United States and other countries.</p>

<h2>Children</h2>
<p>Inner Room is for people of every age. It collects no personal information from anyone, children included.</p>

<h2>Your choices</h2>
<ul>
  <li>Leave the online features unused and Inner Room works entirely offline with what is built in and what you have downloaded. Nothing leaves the phone except in its own backup and the daily copy in iCloud Drive, which you can turn off.</li>
  <li>Delete anything in the app, empty Recently deleted, or delete the app to remove what it kept on the phone. The daily copies in iCloud Drive stay until you delete them in Files &rsaquo; iCloud Drive &rsaquo; Inner Room. Copies in your iCloud or Google backup are managed in your phone&rsquo;s settings.</li>
  <li>There is no account to delete, because we hold nothing that identifies you. The search service&rsquo;s counts and answers are deleted on their own: the counts after seven days, YouTube answers after six hours and photo answers after 24 hours, as described above.</li>
</ul>

<h2>Your rights</h2>
<p>Depending on where you live, you may have the right to ask what personal information we hold about you, and to have it corrected or deleted. For Inner Room we hold none that identifies you. Write to <a href="mailto:{SUPPORT}">{SUPPORT}</a> with any request and we will answer within 30 days.</p>

<h2>Changes and contact</h2>
<p>If this page changes, the date at the top changes with it. Questions go to <a href="mailto:{SUPPORT}">{SUPPORT}</a>.</p>
"""
legal_page("/innerroom/privacy", "Inner Room", "privacy", "Inner Room keeps what you write on your phone and in your own backups. This page says what stays there, what leaves it when you use an online feature, and how to remove what it kept.", SP_PRIVACY, "/img/innerroom/icon.png", key="innerroom", see=["terms", "credits"])

# ---------------------------------------------------------------- inner room terms
IR_TERMS = f"""
<p class="meta">Last updated {INNERROOM_UPDATED} &middot; Inner Room for iPhone and Android &middot; Operated by Avodahsoft, Australia</p>
<p>These terms are an agreement between you and Avodahsoft (&ldquo;we&rdquo;, &ldquo;us&rdquo;) covering the Inner Room app. By using Inner Room you agree to them. If you do not agree, please do not use the app.</p>

<h2>What Inner Room is</h2>
<p>Inner Room is a Christian devotional app for iPhone and Android: Bibles, notes, prayer, declarations, fasting, sermons and podcasts. It is free. There are no ads of our own, no purchases and no accounts.</p>

<h2>Your content</h2>
<ul>
  <li>What you write, record or save stays yours and stays on your phone and in your own backups. Avodahsoft does not receive it. The <a href="/innerroom/privacy">privacy policy</a> says exactly what each feature sends and keeps.</li>
  <li>Keep your own backups of anything important. Inner Room can copy what you made to your iCloud Drive and export it to a file, but it cannot recover what is lost from your phone and your backups.</li>
</ul>

<h2>YouTube</h2>
<p>Inner Room uses YouTube API Services to search YouTube and to show video details, and its videos play in YouTube&rsquo;s own embedded player. <b>By using Inner Room&rsquo;s YouTube features you agree to be bound by the <a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a>.</b> What Google collects through YouTube is covered by the <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a>. The YouTube features are optional, and you can stop using them at any time. Inner Room has no Google sign-in.</p>

<h2>Bibles, books and other works</h2>
<p>The Bible translations, study tools, books, commentaries, recordings, music and other works in Inner Room are the work of others and are used under their own licences. Each is named, with its licence and the credit it asks for, on the <a href="/innerroom/credits">credits and licences</a> page. Online translations and podcasts come from their publishers, under their terms. Podcasts and videos come from their publishers and may carry their own ads. Do not copy or redistribute them except as their licences allow.</p>

<h2>Acceptable use</h2>
<p>Do not try to reverse engineer the app, bypass its limits, overload or disrupt our search and audio services, use them in bulk or by automated means, or use Inner Room for anything unlawful.</p>

<h2>Not professional advice</h2>
<p>Inner Room is for devotion and study. Its fasting tools are not medical advice. Speak to a doctor before you fast if you have a health condition or take medicine.</p>

<h2>Availability and changes</h2>
<p>The Bibles and what you wrote work without the internet. The online features depend on other services and on ours, and we cannot promise they will always be available. We may change or remove features, and we may update these terms. The date at the top changes with them. Continuing to use Inner Room after a change means you accept the updated terms.</p>

<h2>Disclaimer and liability</h2>
<p>Inner Room is provided &ldquo;as is&rdquo; to the extent permitted by law. Nothing in these terms excludes rights you have under the Australian Consumer Law or any other consumer protection law that cannot be excluded. Subject to those rights, we are not liable for indirect or consequential loss, including lost notes or prayers.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of Australia, without limiting any mandatory consumer protection you have where you live.</p>
<p><b>Contact:</b> <a href="mailto:{SUPPORT}">{SUPPORT}</a></p>
"""
legal_page("/innerroom/terms", "Inner Room", "terms", "The short version: Inner Room is free and keeps what you write on your phone, its Bibles and books carry their own licences, and by using its YouTube features you agree to the YouTube Terms of Service.", IR_TERMS, "/img/innerroom/icon.png", key="innerroom", see=["privacy", "credits"])

# The credits the app's About screen used to carry: each licence's attribution word for word
# (assets/packs/manifest.json), the books, recordings and music (src/packs, src/audio/cues.ts) and MADE_WITH
# (src/app/licences.tsx).
CC0 = '<a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>'
CC_BY_4 = '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'


def credit(title, text, source):
    return f'<h3>{title}</h3>\n<p>{text}</p>\n<p class="small dim">{source}</p>\n'


SP_COMMENTARIES = [
    ('Matthew Henry&rsquo;s Concise Commentary', 'Matthew Henry&rsquo;s Concise Commentary on the Whole Bible. Public domain. Text from the Christian Classics Ethereal Library.'),
    ('Jamieson, Fausset and Brown', 'Commentary Critical and Explanatory on the Whole Bible by Robert Jamieson, A. R. Fausset and David Brown (1871). Public domain. Text from the Christian Classics Ethereal Library.'),
    ('Barnes&rsquo; Notes on the New Testament', 'Notes on the New Testament by Albert Barnes (1832&ndash;1851). Public domain. Text from the Christian Classics Ethereal Library.'),
    ('Tyndale Open Study Notes', 'Adapted from Tyndale Open Study Notes, &copy; 2022 Tyndale House Publishers, CC BY-SA 4.0. The original work is available for free at tyndaleopenresources.com. Changes: the format only (notes split into paragraphs at their bullets, references made links).'),
    ('Adam Clarke&rsquo;s Commentary', 'The Holy Bible with a Commentary and Critical Notes by Adam Clarke (1810&ndash;1826). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Clarke.'),
    ('Matthew Henry&rsquo;s Complete Commentary', 'An Exposition of the Old and New Testaments by Matthew Henry (1708&ndash;1710), Romans to Revelation completed by other ministers after his death in 1714. Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module MHC.'),
    ('Calvin&rsquo;s Commentaries', 'Commentaries by John Calvin (1540&ndash;1564), translated for the Calvin Translation Society (1843&ndash;1855). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module CalvinCommentaries.'),
    ('Keil and Delitzsch', 'Biblical Commentary on the Old Testament by C. F. Keil and Franz Delitzsch (1861&ndash;1875), in English translation. Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module KD.'),
    ('The Treasury of David', 'The Treasury of David by C. H. Spurgeon (1869&ndash;1885). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module TDavid.'),
    ('Burkitt&rsquo;s Expository Notes', 'Expository Notes, with Practical Observations, on the New Testament by William Burkitt (1700&ndash;1703). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Burkitt.'),
    ('Catena Aurea', 'Catena Aurea by Thomas Aquinas (about 1263), in the English translation edited by John Henry Newman (1841&ndash;1845). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Catena.'),
    ('John Wesley&rsquo;s Notes', 'Explanatory Notes upon the Old and New Testament by John Wesley (1755&ndash;1766). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Wesley.'),
    ('The People&rsquo;s New Testament', 'The People&rsquo;s New Testament with Explanatory Notes by B. W. Johnson (1891). Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module PNT.'),
    ('Scofield Reference Notes', 'Scofield Reference Notes, 1917 edition, by C. I. Scofield. Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Scofield.'),
    ('Lightfoot on the Talmud and Hebraica', 'A Commentary on the New Testament from the Talmud and Hebraica by John Lightfoot (1602&ndash;1675), English edition of 1859, on the four Gospels. Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Lightfoot.'),
    ('Abbott&rsquo;s Illustrated New Testament', 'The Illustrated New Testament by John S. C. Abbott and Jacob Abbott (1878), on all 27 books of the New Testament, electronic edition by Ernie Stefanik. Public domain. Text from the CrossWire Bible Society&rsquo;s SWORD module Abbott.'),
]

SP_BOOKS = [
    ('Ever-Increasing Faith', 'Ever-Increasing Faith by Smith Wigglesworth (1924). Public domain. Text from the Library of Congress copy of the 1924 edition, scanned by the Internet Archive, and checked here against the page images.'),
    ('Power Through Prayer', 'Power Through Prayer by E. M. Bounds (1912). Public domain. Text from Project Gutenberg, ebook #65115.'),
    ('Holy in Christ', 'Holy in Christ by Andrew Murray (1887). Public domain. Text from Project Gutenberg, ebook #26990.'),
    ('Humility', 'Humility by Andrew Murray (1895). Public domain. Text from Project Gutenberg, ebook #57121.'),
    ('The Ministry of Intercession', 'The Ministry of Intercession by Andrew Murray (1897). Public domain. Text from Project Gutenberg, ebook #29296.'),
    ('The Master&rsquo;s Indwelling', 'The Master&rsquo;s Indwelling by Andrew Murray (1895). Public domain. Text from Project Gutenberg, ebook #12854.'),
    ('Lord, Teach Us to Pray', 'Lord, Teach Us to Pray by Andrew Murray (1896). Public domain. Text from Project Gutenberg, ebook #26709.'),
    ('Jesus Himself', 'Jesus Himself by Andrew Murray (1893). Public domain. Text from Project Gutenberg, ebook #26003.'),
    ('With Christ in the School of Prayer', 'With Christ in the School of Prayer by Andrew Murray (1885). Public domain. Text from the Christian Classics Ethereal Library (ccel.org), from the Fleming H. Revell edition.'),
    ('Absolute Surrender', 'Absolute Surrender by Andrew Murray (1895). Public domain. Text from the Christian Classics Ethereal Library (ccel.org), from the Moody Press edition.'),
    ('Purpose in Prayer', 'Purpose in Prayer by E. M. Bounds (1920). Public domain. Text from Project Gutenberg, ebook #66112.'),
    ('The Essentials of Prayer', 'The Essentials of Prayer by E. M. Bounds (1925). Public domain. Text from Project Gutenberg, ebook #73271.'),
    ('Prayer and Praying Men', 'Prayer and Praying Men by E. M. Bounds (1921). Public domain. Text from Project Gutenberg, ebook #70657.'),
    ('The Reality of Prayer', 'The Reality of Prayer by E. M. Bounds (1924). Public domain. Text from Project Gutenberg, ebook #73032.'),
    ('The Person and Work of the Holy Spirit', 'The Person and Work of the Holy Spirit by R. A. Torrey (1910). Public domain. Text from Project Gutenberg, ebook #30241.'),
    ('How to Succeed in the Christian Life', 'How to Succeed in the Christian Life by R. A. Torrey (1906). Public domain. Text from Project Gutenberg, ebook #55743.'),
    ('The Fundamental Doctrines of the Christian Faith', 'The Fundamental Doctrines of the Christian Faith by R. A. Torrey (1918). Public domain. Text from Project Gutenberg, ebook #52648.'),
    ('How to Bring Men to Christ', 'How to Bring Men to Christ by R. A. Torrey (1893). Public domain. Text from Project Gutenberg, ebook #51931.'),
    ('Secret Power', 'Secret Power by D. L. Moody (1881). Public domain. Text from Project Gutenberg, ebook #33341.'),
    ('The Way to God', 'The Way to God by D. L. Moody (1884). Public domain. Text from Project Gutenberg, ebook #30449.'),
    ('Prevailing Prayer', 'Prevailing Prayer by D. L. Moody (1884). Public domain. Text from Project Gutenberg, ebook #61883.'),
    ('Sovereign Grace', 'Sovereign Grace by D. L. Moody (1891). Public domain. Text from Project Gutenberg, ebook #30657.'),
    ('Around the Wicket Gate', 'Around the Wicket Gate by C. H. Spurgeon (1890). Public domain. Text from Project Gutenberg, ebook #60669.'),
    ('Days of Heaven Upon Earth', 'Days of Heaven Upon Earth by A. B. Simpson (1897). Public domain. Text from Project Gutenberg, ebook #28416.'),
    ('The Gospel of Healing', 'The Gospel of Healing by A. B. Simpson (1915). Public domain. Text from the 1915 revised edition, as reprinted by Christian Publications, Harrisburg, scanned by the Internet Archive, and checked here against the page images.'),
    ('The Imitation of Christ', 'The Imitation of Christ by Thomas &agrave; Kempis (1427), translated by William Benham. Public domain. Text from Project Gutenberg, ebook #1653.'),
    ('The Practice of the Presence of God', 'The Practice of the Presence of God by Brother Lawrence (1692). Public domain. Text from Project Gutenberg, ebook #13871.'),
    ('The Pilgrim&rsquo;s Progress', 'The Pilgrim&rsquo;s Progress by John Bunyan (1678). Public domain. Text from Project Gutenberg, ebook #131.'),
    ('Grace Abounding to the Chief of Sinners', 'Grace Abounding to the Chief of Sinners by John Bunyan (1666). Public domain. Text from Project Gutenberg, ebook #654.'),
    ('The Confessions', 'The Confessions by Augustine of Hippo (400), translated by E. B. Pusey. Public domain. Text from Project Gutenberg, ebook #3296.'),
    ('In His Steps', 'In His Steps by Charles M. Sheldon (1896). Public domain. Text from Project Gutenberg, ebook #4540.'),
    ('Answers to Prayer', 'Answers to Prayer by George M&uuml;ller (1895), edited by A. E. C. Brooks. Public domain. Text from Project Gutenberg, ebook #25891.'),
    ('A Retrospect', 'A Retrospect by J. Hudson Taylor (1894). Public domain. Text from Project Gutenberg, ebook #26744.'),
    ('Lectures on Revivals of Religion', 'Lectures on Revivals of Religion by Charles G. Finney (1835). Public domain. Text from the Christian Classics Ethereal Library (ccel.org), from the Fleming H. Revell edition.'),
    ('Signs and Wonders', 'Signs and Wonders by Maria Woodworth-Etter (1916). Public domain. Text from Wikisource, proofread by its volunteers from the 1916 edition.'),
    ('Selected Sermons', 'Selected Sermons by John Wesley (1771). Public domain. Text from Project Gutenberg, ebooks #59743, #63452, #63909 and #68320.'),
    ('Selected Sermons', 'Selected Sermons by George Whitefield (1771). Public domain. Text from Project Gutenberg, ebooks #77034 and #77041.'),
    ('The Story of the Welsh Revival as Told by Eyewitnesses', 'The Story of the Welsh Revival as Told by Eyewitnesses by Evan Roberts (1905), with Arthur Goodrich, G. Campbell Morgan, W. T. Stead, Evan Hopkins, E. W. Moore and others. Public domain. Text from the third edition (Fleming H. Revell, 1905), scanned by the Internet Archive from the Claremont School of Theology copy, and checked here against the page images.'),
    ('Letters and Reports', 'Letters and Reports by John G. Lake (1909). Public domain. Text from Leaves of Healing (scanned by IAPSOP for the Internet Archive), The Pentecost, The Latter Rain Evangel and Confidence (scanned by the Flower Pentecostal Heritage Center), and checked here against the page images. A few passages are left out, as the opening note says.'),
]

SP_RECORDINGS = [
    ('Holy in Christ', 'Christopher Smith', 'https://librivox.org/holy-in-christ-by-andrew-murray/'),
    ('Humility', 'Nathan', 'https://librivox.org/humility-the-beauty-of-holiness/'),
    ('The Ministry of Intercession', 'Christopher Smith', 'https://librivox.org/the-ministry-of-intercession-by-andrew-murray/'),
    ('The Master&rsquo;s Indwelling', 'Christopher Smith', 'https://librivox.org/the-masters-indwelling-by-andrew-murray/'),
    ('Jesus Himself', 'Christopher Smith', 'https://librivox.org/jesus-himself-by-andrew-murray/'),
    ('With Christ in the School of Prayer', 'Joy Chan', 'https://librivox.org/with-christ-in-the-school-of-prayer-by-andrew-murray/'),
    ('Absolute Surrender', 'Joy Chan', 'https://librivox.org/absolute-surrender-by-andrew-murray/'),
    ('The Essentials of Prayer', 'Elsa Gallo', 'https://librivox.org/the-essentials-of-prayer-by-edward-m-bounds/'),
    ('The Person and Work of the Holy Spirit', 'MaryAnn', 'https://librivox.org/the-holy-spirit-by-reuben-archer-torrey/'),
    ('How to Succeed in the Christian Life', 'Dorcas Oliver', 'https://librivox.org/how-to-succeed-in-the-christian-life-by-reuben-archer-torrey/'),
    ('The Fundamental Doctrines of the Christian Faith', 'MaryAnn', 'https://librivox.org/the-fundamental-doctrines-of-the-christian-faith-by-reuben-archer-torrey/'),
    ('Prevailing Prayer', 'MaryAnn', 'https://librivox.org/prevailing-prayer-by-dwight-l-moody/'),
    ('Around the Wicket Gate', 'Steven Warner', 'https://librivox.org/around-the-wicket-gate-by-charles-h-spurgeon-2/'),
    ('The Imitation of Christ', 'David Barnes', 'https://librivox.org/the-imitation-of-christ-by-thomas-a-kempis/'),
    ('The Practice of the Presence of God', 'Kirsten Ferreri', 'https://librivox.org/the-practice-of-the-presence-of-god-by-brother-lawrence/'),
    ('The Pilgrim&rsquo;s Progress', 'Joy Chan', 'https://librivox.org/the-pilgrims-progress-by-john-bunyan/'),
    ('Grace Abounding to the Chief of Sinners', 'Stephen Escalera', 'https://librivox.org/grace-abounding-to-the-chief-of-sinners-by-john-bunyan/'),
    ('The Confessions', 'MaryAnn', 'https://librivox.org/the-confessions-by-saint-augustine-of-hippo/'),
    ('In His Steps', '9 volunteers', 'https://librivox.org/in-his-steps-by-charles-monroe-sheldon/'),
    ('Answers to Prayer', 'David Barnes', 'https://librivox.org/answers-to-prayer-from-george-mullers-narratives-by-george-muller/'),
    ('A Retrospect', '4 volunteers', 'https://librivox.org/a-retrospect-by-j-hudson-taylor/'),
    ('Selected Sermons', '6 volunteers', 'https://librivox.org/sermons-on-several-occasions-first-series-by-john-wesley/'),
]


def sp_list(rows):
    return "".join(credit(t, a, "") .replace('<p class="small dim"></p>\n', "") for t, a in rows)


def sp_recordings():
    return "".join(credit(t, f"Read by {r}.", f'LibriVox, public domain &middot; <a href="{u}">librivox.org</a>') for t, r, u in SP_RECORDINGS)


SP_MUSIC = [("Echoes of Home", "echoes-of-home"), ("Amberlight", "amberlight"), ("Penumbra", "penumbra"), ("Unraveling", "unraveling"), ("Clear Skies", "clear-skies"),
            ("Resolutions", "resolutions"), ("Shoulders of Giants", "shoulders-of-giants"), ("Passage of Time", "passage-of-time"), ("Hymn to the Dawn", "hymn-to-the-dawn"),
            ("Memories of Stone", "memories-of-stone"), ("Chasing Daylight", "chasing-daylight")]


def sp_music():
    out = credit("Goldberg Variations, Aria and Variations 13, 15 and 25 (J. S. Bach)", "Kimiko Ishizaka.", f'The Open Goldberg Variations &middot; {CC0} &middot; <a href="https://archive.org/details/The_Open_Goldberg_Variations-11823">archive.org</a>')
    return out + "".join(credit(t, "Scott Buckley.", f'Released under {CC_BY_4} &middot; <a href="https://www.scottbuckley.com.au/library/{u}/">scottbuckley.com.au</a>') for t, u in SP_MUSIC)


SP_CREDITS = f"""
<p class="meta">Last updated {INNERROOM_UPDATED} &middot; Inner Room for iPhone and Android</p>

<h2>Bibles</h2>
{credit("King James Version", "King James Version (1769 text). Public domain outside the United Kingdom, where it is under Crown copyright.", 'Public domain &middot; <a href="https://ebible.org/kjv/">eBible.org</a>')}
{credit("Berean Standard Bible", "Berean Standard Bible. Dedicated to the public domain (CC0) by Bible Hub and the Berean Bible Translation Committee, 2023.", f'{CC0} &middot; <a href="https://bereanbible.com">bereanbible.com</a>')}
{credit("World English Bible", "World English Bible. Public domain. &ldquo;World English Bible&rdquo; is a trademark of eBible.org.", 'Public domain &middot; <a href="https://ebible.org/engwebp/">eBible.org</a>')}
{credit("American Standard Version", "American Standard Version (1901). Public domain.", 'Public domain &middot; <a href="https://ebible.org/asv/">eBible.org</a>')}
{credit("Translations read online", "Modern translations are read live from YouVersion, and the New Living Translation from Tyndale House Publishers. None is stored on the phone, and every chapter is shown with its publisher&rsquo;s copyright notice.", "Holy Bible, New Living Translation, copyright &copy; 1996, 2004, 2015 by Tyndale House Foundation. Used by permission of Tyndale House Publishers. All rights reserved.")}
<h2>Study</h2>
<p>The original-words study carries this credit, as the licences of its sources ask.</p>
<div class="callout"><p>Hebrew, Aramaic and Greek words from the Berean Standard Bible translation tables (public domain). Hebrew lexicon: Strong&rsquo;s Hebrew Dictionary and Brown-Driver-Briggs, from the Open Scriptures Hebrew Lexicon (CC BY 4.0). Hebrew glosses and transliterations, and the Greek lexicon from Abbott-Smith: STEPBible.org, Tyndale House Cambridge (CC BY 4.0).</p></div>
{credit("Hebrew, Aramaic and Greek words", "From the Berean Standard Bible translation tables.", 'Public domain &middot; <a href="https://berean.bible/downloads.htm">berean.bible</a>')}
{credit("Brown-Driver-Briggs and Strong&rsquo;s Hebrew", "From the Open Scriptures Hebrew Lexicon.", f'{CC_BY_4} &middot; <a href="https://github.com/openscriptures/HebrewLexicon">Open Scriptures</a>')}
{credit("Word meanings and sounds, and the Greek lexicon (Abbott-Smith)", "STEPBible.org, Tyndale House Cambridge.", f'{CC_BY_4} &middot; <a href="https://github.com/STEPBible/STEPBible-Data">STEPBible</a>')}
{credit("Cross-references", "Cross-references from OpenBible.info, licensed under a Creative Commons Attribution licence.", 'CC BY &middot; <a href="https://www.openbible.info/labs/cross-references/">OpenBible.info</a>')}
<h2>Commentaries</h2>
<p>Commentaries are downloaded from Avodahsoft&rsquo;s own audio server when you choose them.</p>
{sp_list(SP_COMMENTARIES)}
<h2>Devotional</h2>
{credit("Morning and Evening", "Morning and Evening by C. H. Spurgeon (1865). Public domain. Text scanned from the Hendrickson edition and prepared by Ernie Stefanik, from the Christian Classics Ethereal Library.", 'Public domain &middot; <a href="https://www.ccel.org/ccel/spurgeon/morneve">ccel.org</a>')}
<h2>Books</h2>
<p>The books are public domain, so no credit is owed. Each is named here with where its text came from.</p>
{sp_list(SP_BOOKS)}
<h2>Recorded readings of the Bible</h2>
<p>The King James Version is read aloud in voices made with Kokoro, an open speech model by hexgrad (Apache 2.0). Avodahsoft made the recordings ahead of time and serves them from audio.avodahsoft.com. The phone keeps recently played chapters so they play again without the internet, and the readings with music play one of the pieces under Music below beneath the voice.</p>
{credit("Kokoro, the narrators&rsquo; voices", "hexgrad.", 'Apache 2.0 &middot; <a href="https://huggingface.co/hexgrad/Kokoro-82M">Kokoro-82M</a>')}
<h2>The natural voice for declarations</h2>
<p>On iPhone with iOS 18 or later, declarations can be read aloud by Phonon, an open speech model that runs on the phone. It is downloaded once, when you choose, from where its makers publish it.</p>
{credit("Phonon 31m, the model and its voices", "Gradium.", 'Apache 2.0 &middot; <a href="https://github.com/gradium-ai/xn-ptts">gradium-ai/xn-ptts</a>')}
{credit("The Phonon runtime", "Gradium.", 'MIT or Apache 2.0, at your choice &middot; <a href="https://github.com/gradium-ai/xn-ptts">gradium-ai/xn-ptts</a>')}
<h2>Books read aloud</h2>
<p>These recordings are by LibriVox volunteers and are in the public domain. No credit is owed; each reader is named anyway.</p>
{sp_recordings()}
<h2>Music</h2>
{sp_music()}
<h2>Photographs</h2>
<p>The photographs behind the verse for today, the reading plans and verse pictures come from two sources. Neither licence asks for a credit, and each is linked here. A photo found with the photo search in a verse picture comes from Pixabay, under the same licence, and is credited to Pixabay where it is shown.</p>
{credit("Unsplash", "6 photographers.", '<a href="https://unsplash.com/license">Unsplash License</a>')}
{credit("Pixabay", "77 photographers.", '<a href="https://pixabay.com/service/license-summary/">Pixabay Content License</a>')}
<h2>Design, type and icons</h2>
{credit("freud UI Kit", "By strangehelix.bio.", f'{CC_BY_4} &middot; <a href="https://strangehelix.bio">strangehelix.bio</a>')}
{credit("Inter, Literata, EB Garamond, Atkinson Hyperlegible and Frank Ruhl Libre", "The typefaces of the app.", '<a href="https://openfontlicense.org">SIL Open Font License</a>')}
{credit("Lucide", "The icons.", 'ISC licence &middot; <a href="https://lucide.dev">lucide.dev</a>')}
<h2>Software</h2>
<p>Inner Room is built with open-source software, among it React Native and React, Expo, TipTap and the 10tap editor, Reanimated, react-native-svg, react-native-webview, fflate and SQLite. Each is used under its own licence, most under the MIT licence, and SQLite is in the public domain.</p>

<h2>A missing credit</h2>
<p>If your work is here and its credit is missing or wrong, write to <a href="mailto:{SUPPORT}">{SUPPORT}</a> and we will put it right.</p>
"""
legal_page("/innerroom/credits", "Inner Room", "credits", "Inner Room is built on the work of translators, scholars, photographers and programmers who made it free to use. This page names each one, with its licence and the credit it asks for.", SP_CREDITS, "/img/innerroom/icon.png", key="innerroom", see=["privacy", "terms"])

KP_TERMS = f'''
<p class="meta">Last updated {PAPERSUITE_UPDATED} &middot; PaperSuite for iPhone &middot; Operated by Avodahsoft, Australia</p>
<p>These terms are an agreement between you and Avodahsoft (&ldquo;we&rdquo;, &ldquo;us&rdquo;) covering the PaperSuite app and the services behind it. By using PaperSuite you agree to them. If you do not agree, please do not use the app.</p>

<h2>What PaperSuite is</h2>
<p>PaperSuite is a notebook for iPhone: notes with photos, reminders and folders; a PDF hub for scanning, converting, merging, filling in, marking up and signing documents; a habit tracker with streaks, challenges and a calendar; and, with PaperSuite Pro, an AI assistant that answers questions about your notes and helps you write.</p>

<h2>Your content</h2>
<ul>
  <li>Everything you write, scan, sign or attach stays yours. We only handle it to provide the service to you, as described in the <a href="/papersuite/privacy">privacy policy</a>.</li>
  <li>Only scan, import or sign documents you are entitled to use.</li>
  <li>PaperSuite keeps your content on your device unless you sign in. Keep backups of anything important, for example with iPhone backups or Export notes. A locked note is hidden behind Face ID; it is not separately encrypted.</li>
</ul>

<h2>Accounts</h2>
<p>An account is optional and uses Sign in with Apple. It adds backup and sync of your notes and habits. You are responsible for activity under your account, and you can delete it at any time from the Profile screen.</p>

<h2>PaperSuite Pro</h2>
<ul>
  <li>PaperSuite Pro is an auto-renewing subscription, monthly or yearly, purchased through Apple&rsquo;s App Store. The price is shown in the app before you buy, and any free trial and its length are shown with it.</li>
  <li>Payment is charged to your Apple ID when you confirm the purchase, or when a free trial ends. The subscription renews automatically unless you turn it off at least 24 hours before the end of the current period, in your iPhone&rsquo;s Settings under your name and Subscriptions. Refunds are handled by Apple under its policies.</li>
  <li>Deleting your account does not cancel a subscription. Your statutory rights are not affected.</li>
  <li>Pro includes a monthly allowance of AI requests, with a daily ceiling, both shown in the app. We may adjust allowances and features over time and will say so in the app.</li>
</ul>

<h2>AI features</h2>
<ul>
  <li>Answers and writing suggestions are produced by an AI model and can be wrong, incomplete or out of date. Check anything that matters before you rely on it. They are not medical, legal, financial or other professional advice.</li>
  <li>PaperSuite shows a suggestion before it changes anything; you decide what to keep.</li>
  <li>Do not use the AI features to create unlawful, harmful or abusive content, or to try to get around their limits.</li>
</ul>

<h2>Signing documents</h2>
<p>PaperSuite lets you draw a signature and place it on a document. It is not a certified electronic-signature service and does not verify identity. Whether a signature made this way is valid for a particular document is for you and the other parties to decide.</p>

<h2>Acceptable use</h2>
<p>Do not attempt to reverse engineer, bypass limits, disrupt or overload the service, access another user&rsquo;s data, or use PaperSuite for anything unlawful. Automated or bulk use of the AI service is not permitted.</p>

<h2>Availability, updates and changes</h2>
<p>We aim to keep the online services running but cannot promise uninterrupted availability; everything on your device keeps working without them. PaperSuite may download fixes and improvements automatically when it starts. We may change, suspend or discontinue features, and we may update these terms. When a change is significant we will tell you in the app; continuing to use PaperSuite after that means you accept the updated terms.</p>

<h2>Disclaimer and liability</h2>
<p>PaperSuite is provided &ldquo;as is&rdquo; to the extent permitted by law. Nothing in these terms excludes rights you have under the Australian Consumer Law or any other consumer protection law that cannot be excluded. Subject to those rights, we are not liable for indirect or consequential loss, including lost notes or documents, and our total liability to you in connection with PaperSuite is limited to the amount you paid us for the service in the 12 months before the claim arose.</p>

<h2>Termination</h2>
<p>You can stop using PaperSuite and delete your account at any time. We may suspend or close accounts that breach these terms. On termination your access to the online services ends; content stored on your device remains yours.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of Australia, without limiting any mandatory consumer protection you have where you live.</p>
<p><b>Contact:</b> <a href="mailto:{MAIL}">{MAIL}</a></p>
'''
legal_page("/papersuite/terms", "PaperSuite", "terms", "The short version: your notes and documents stay yours, Pro is a subscription you can cancel through Apple at any time, and AI answers are suggestions you check.", KP_TERMS, "/img/photos/night.jpg")

# ---------------------------------------------------------------- goldbill legal
# From ~/Desktop/Invoicing docs/PRIVACY-POLICY.md (30 November 2026, written from the code at 1d30ce4): change this
# page when the app changes what it keeps or sends. The app's Plans sheet and its App Store listing link here.
GOLDBILL_UPDATED = "30 November 2026"
GB_PRIVACY = f"""
<p class="meta">Last updated {GOLDBILL_UPDATED} &middot; Goldbill for iPhone, in Australia &middot; Made by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> Goldbill has no account, no server of its own, no advertising, no analytics and no tracking. Everything you make is kept on your iPhone and, unless you turn it off, in a backup in your own iCloud. Avodahsoft never receives your invoices, your clients&rsquo; details, your figures or your receipts. Two things leave the phone: what you choose to send or share, to where you choose; and, if you look at or buy a plan, the purchase details Apple and RevenueCat need to confirm your subscription, with a random number that is not linked to you.</div>

<h2>Who we are</h2>
<p>Goldbill is made by Avodahsoft, a software company based in Australia. It is made for Australian businesses and is available on the App Store in Australia only. Questions about this policy, or about your privacy in the app, go to <a href="mailto:{SUPPORT}">{SUPPORT}</a>.</p>

<h2>What stays on your phone</h2>
<ul>
  <li><b>Everything you make.</b> Your business details (name, ABN, address, and payment details such as PayID and bank account), clients, vehicles and sites, items, invoices, quotes, credit notes, payments you record, expenses, repeating invoices and settings. They are kept in the app&rsquo;s own database on your iPhone.</li>
  <li><b>Receipt photos and your logo.</b> A receipt you photograph or pick, and the logo you choose, are copied into the app on your phone. Reading a receipt&rsquo;s total and date happens on the phone, using the iPhone&rsquo;s own text recognition. The photo and what it says are never uploaded.</li>
  <li><b>Your reports.</b> The income and GST report is worked out on your phone from your own records. It is a helper for the BAS you lodge yourself. Goldbill has no link to the ATO or to any other body, and sends your figures to no one.</li>
  <li><b>Imports.</b> A spreadsheet (CSV) you import from another app is read on your phone.</li>
  <li><b>The lock, your plan and your numbering.</b> Whether the lock is on, the plan you are on and the last invoice numbers used are kept in the iPhone&rsquo;s Keychain.</li>
  <li><b>Copies kept before a restore.</b> When you restore a backup, what was on the phone is kept beside it for 30 days, on your phone, in case you want it back, and is then removed.</li>
</ul>
<p>There is no account and no sign-in. Nothing you make ever reaches Avodahsoft.</p>

<h2>Your clients&rsquo; details</h2>
<p>The names, addresses, emails and phone numbers of your clients are yours, kept on your phone and in your own backups. Avodahsoft never receives them and cannot see them. You decide who you invoice and what you send them, and you are responsible for how you use their details.</p>

<h2>What leaves your phone</h2>
<ul>
  <li><b>Sending and sharing.</b> An invoice, quote, credit note, statement, export or backup file leaves the phone only when you send or share it, and only to where you choose: Mail, Messages, AirDrop, Files, a printer or another app. Goldbill hands the PDF or file to the iPhone&rsquo;s own share sheet or its Mail and Messages screens; from there it is handled by the app you chose. What you put on an invoice (your ABN, your payment details, your client&rsquo;s name) is on the PDF you send.</li>
  <li><b>Pay links on your invoices.</b> If you add a PayPal name, the invoice carries a PayPal link and a code your client can scan. The code is drawn on your phone. PayPal is contacted only when your client opens the link, under PayPal&rsquo;s own privacy policy.</li>
  <li><b>Plans and purchases.</b> If you look at or buy a plan, RevenueCat confirms it, as the next section explains.</li>
  <li><b>Your own iCloud.</b> Described under Backups below. It goes to your Apple Account, not to Avodahsoft.</li>
  <li><b>Links you open.</b> Terms, Privacy and &ldquo;Manage plan&rdquo; open in Safari or the App Store.</li>
</ul>
<p>Goldbill makes no other connection to the internet. It works with no signal.</p>

<h2>Plus, Pro and purchases</h2>
<p>Plus and Pro are auto-renewing subscriptions sold through Apple. Apple takes the payment, and neither Avodahsoft nor Goldbill sees your card details. To know whether a subscription is active, Goldbill uses RevenueCat. When the app opens, and when you buy or restore a plan, RevenueCat receives a random number its software made on your phone, your purchase records from Apple for Goldbill, and technical details such as the app&rsquo;s version and your iPhone&rsquo;s system version, and, as with any request over the internet, your phone&rsquo;s network address. The random number is not your Apple Account, and it is not linked to your name, your business or anything you keep in the app.</p>

<h2>Backups</h2>
<ul>
  <li><b>iCloud, on by default.</b> While iCloud Drive is on for Goldbill, the app keeps one backup of your data, with your receipt photos and logo, in its own folder in your iCloud. It is brought up to date when you open the app and when you leave it. To stop it, turn the switch off in Settings &rsaquo; Backup. That stops new copies; the copy already there stays, even if you delete the app, until you remove it in your iPhone&rsquo;s Settings, under your name, iCloud and then the storage list, where Goldbill is named. It is under your Apple Account and its protection, and Avodahsoft never sees it.</li>
  <li><b>Your iPhone&rsquo;s own backup.</b> The app&rsquo;s storage goes into your iPhone&rsquo;s iCloud or computer backup with the rest of the phone. These backups are under your account, and Avodahsoft never sees them.</li>
  <li><b>A backup file.</b> You can save everything to one file and keep it wherever you choose. The file is not encrypted, so keep it somewhere private. Opening a backup file in Goldbill replaces what is on the phone only after you say yes.</li>
  <li><b>Export.</b> You can export your records as spreadsheets and PDFs, for yourself or your accountant, on every plan. The export goes only to where you send it.</li>
</ul>

<h2>Permissions</h2>
<ul>
  <li><b>Camera.</b> Only to photograph a receipt, when you choose to.</li>
  <li><b>Photos.</b> Only the photo you pick, through the iPhone&rsquo;s own picker, for a receipt or your logo. The app does not see the rest of your library.</li>
  <li><b>Contacts.</b> Only the person you pick, through the iPhone&rsquo;s own picker, to add as a client. The app does not see the rest of your contacts and writes nothing to them.</li>
  <li><b>Notifications.</b> For the reminder that a repeating invoice is ready. Reminders are scheduled on your phone; nothing is sent to them from a server. A reminder shows the client&rsquo;s name and the amount on your lock screen unless you turn previews off in your iPhone&rsquo;s Settings &rsaquo; Notifications.</li>
  <li><b>Face ID, Touch ID or passcode.</b> To open the app when you turn on the lock in Settings &rsaquo; Privacy. Your iPhone does the check, and Goldbill only hears yes or no; it never receives biometric data. The lock keeps the app closed to others. It does not encrypt what is stored.</li>
</ul>
<p>Goldbill does not use your location or your microphone.</p>

<h2>What we do not do</h2>
<ul>
  <li>No advertising and no advertising identifiers.</li>
  <li>No analytics, crash reporting or tracking of any kind, in the app or across other apps and websites.</li>
  <li>No account, and no profile of you.</li>
  <li>No selling, renting or sharing of personal information.</li>
  <li>No link to the ATO, to your bank or to any accounting service. A file you export for Xero is a file you send yourself.</li>
</ul>

<h2>Service providers</h2>
<table><tr><th>Provider</th><th>Used for</th><th>What it receives</th></tr>
<tr><td>Apple</td><td>The App Store, payments for Plus and Pro, iCloud</td><td>Handled under Apple&rsquo;s privacy policy; your backup is in your own iCloud</td></tr>
<tr><td>RevenueCat</td><td>Confirming whether a subscription is active</td><td>A random number made on your phone, your purchase records for Goldbill, technical details such as the app&rsquo;s and iPhone&rsquo;s versions, and the network address</td></tr>
<tr><td>Cloudflare</td><td>Hosting avodahsoft.com</td><td>Standard web request data when you open a page; no app data</td></tr></table>
<p>Avodahsoft shares nothing with anyone beyond what is listed here. Apple and RevenueCat may handle these requests in the United States and other countries, under their own privacy policies.</p>

<h2>Children</h2>
<p>Goldbill is a tool for people who run a business and is not directed at children. It collects no personal information from anyone.</p>

<h2>Your choices</h2>
<ul>
  <li>Delete anything in the app, or delete the app, to remove what it kept on the phone.</li>
  <li>Turn iCloud backup off in Settings &rsaquo; Backup, and remove the copy already in iCloud from your iPhone&rsquo;s Settings, under your name and iCloud. Copies in your iPhone&rsquo;s own backup are managed in the phone&rsquo;s settings.</li>
  <li>Cancel or change a subscription in your App Store account settings. If a plan ends, everything you made stays yours and stays on your phone.</li>
  <li>There is no account to delete, because we hold nothing that identifies you.</li>
</ul>

<h2>Your rights</h2>
<p>Depending on where you live, you may have the right to ask what personal information we hold about you, and to have it corrected or deleted. In Australia these rights come from the Privacy Act 1988. For Goldbill we hold none that identifies you: your records are on your phone and in your own backups, where you can see, change, export and delete them yourself. Write to <a href="mailto:{SUPPORT}">{SUPPORT}</a> with any request and we will answer within 30 days.</p>

<h2>Changes and contact</h2>
<p>If this page changes, the date at the top changes with it. Questions go to <a href="mailto:{SUPPORT}">{SUPPORT}</a>.</p>
"""
legal_page("/goldbill/privacy", "Goldbill", "privacy", "Goldbill keeps your invoices, quotes, clients and expenses on your iPhone and in your own backups. This page says what stays there, what leaves the phone and when, and how to remove what it kept.", GB_PRIVACY, "/img/goldbill/icon.png")

# The app's Terms of Use link opens Apple's standard licence agreement, so this page points there and adds no terms of its own.
APPLE_EULA = "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
GB_TERMS = f"""
<p class="meta">Last updated {GOLDBILL_UPDATED} &middot; Goldbill for iPhone, in Australia &middot; Made by Avodahsoft, Australia</p>
<div class="callout"><b>In one paragraph.</b> Goldbill is licensed to you under Apple&rsquo;s standard licence agreement for apps from the App Store, the same one the Terms of Use link in the app opens. There are no separate terms of our own. This page points to that agreement and sets out how the plans work.</div>

<h2>The licence agreement</h2>
<p>Your use of Goldbill is governed by Apple&rsquo;s <a href="{APPLE_EULA}" rel="noopener">Licensed Application End User License Agreement</a> (the &ldquo;standard EULA&rdquo;). Nothing on this page replaces or adds to it.</p>

<h2>Plans and subscriptions</h2>
<p>Goldbill is free to use, with 10 invoices and 10 quotes a month. Plus and Pro are auto-renewing subscriptions, monthly or yearly, sold through Apple. The price is shown in the app and on the App Store before you buy, and payment is charged to your Apple Account when you confirm. A subscription renews automatically unless it is cancelled at least 24 hours before the end of the period. Manage or cancel it in your App Store account settings; refunds are handled by Apple. If a plan ends, everything you made stays yours and stays on your phone.</p>

<h2>Your records</h2>
<p>What you make in Goldbill is yours and is kept on your iPhone and in your own backups, as the <a href="/goldbill/privacy">privacy policy</a> explains. Keep a backup of anything important: Goldbill can copy your data to your iCloud and save it to a file, but it cannot recover what is lost from your phone and your backups. The income and GST report is a helper for the BAS you lodge yourself, worked out from what you entered. It is not tax advice; check your figures with your accountant or the ATO if you are unsure.</p>

<h2>Contact</h2>
<p>Questions about Goldbill go to <a href="mailto:{SUPPORT}">{SUPPORT}</a>.</p>
"""
legal_page("/goldbill/terms", "Goldbill", "terms", "Goldbill is licensed under Apple&rsquo;s standard licence agreement for App Store apps. This page points to it and says how the plans work, with no terms of our own added.", GB_TERMS, "/img/goldbill/icon.png")

# ---------------------------------------------------------------- 404, robots, sitemap, favicon
NOTFOUND = f'''
<section class="page-head not-found">
  <div class="wrap center">
    <p class="kicker reveal">404</p>
    <h1 class="words">That page is <em>not here.</em></h1>
    <p class="lead reveal" style="--i:2">The link may be old. Try the home page, or write to us if you were looking for something specific.</p>
    <div class="actions reveal" style="--i:3"><a class="btn btn-dark" href="/">Go home {ARR}</a><a class="btn btn-line" href="/contact">Contact</a></div>
  </div>
</section>'''
page("/404", "Page not found", "That page is not here.", NOTFOUND, out="/404.html")

write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
paths = ["/", "/gigpal", "/kilojo", "/papersuite", "/lector", "/work", "/services", "/studio", "/contact", "/gigpal/privacy", "/gigpal/terms", "/kilojo/privacy", "/kilojo/terms", "/papersuite/privacy", "/papersuite/terms", "/innerroom", "/innerroom/privacy", "/innerroom/terms", "/innerroom/credits", "/goldbill", "/goldbill/privacy", "/goldbill/terms"]
write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in paths) + "</urlset>\n")
write("/favicon.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="24" fill="#0B6650"/><path d="{MARK_A}" transform="{MARK_AT}" fill="none" stroke="{MINT}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/><path d="{MARK_B}" transform="{MARK_AT}" fill="none" stroke="#FFFFFF" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
print("done")
