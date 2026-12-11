#!/usr/bin/env python3
"""
Builds the portfolio's pages from one set of templates.

You never need to run this — the .html files it produces are already
in the folder and open on their own. It exists so every page shares
the same nav, footer and markup, and so all the words live in one
place instead of eight copies drifting apart.

    python3 build.py

Runs on any Python 3.
"""
import pathlib, html, hashlib, re, json

# ── SET THIS BEFORE DEPLOYING ────────────────────────────────────────
# Link previews (LinkedIn, WhatsApp, Slack, iMessage) and canonical URLs
# need an absolute address. Leave it empty and those tags are omitted
# rather than emitted wrong; the build prints a reminder.
#   e.g. SITE = "https://karthikeya.co"
SITE = "https://karthikeya-portfolio-v2.vercel.app"
# ─────────────────────────────────────────────────────────────────────

OUT = pathlib.Path(__file__).parent
ASSET_VERSION = hashlib.sha256(
    (OUT / "assets/css/style.css").read_bytes()
    + (OUT / "assets/js/main.js").read_bytes()
).hexdigest()[:12]

MAIL = "karthikgadadhasu1@gmail.com"
PHONE = "+91 63036 93144"
PHONE_HREF = "+916303693144"
LINKEDIN = "https://www.linkedin.com/in/karthikeya-gadadhasu"
OG_IMAGE = "assets/img/og-card.jpg"   # 1200x630 link-preview card
YEAR = 2026
UPDATED = "October 2026"   # shown in the footer; bump it when you change the site

# Every page the site publishes, in sitemap order.
PAGES = ["index.html", "work.html", "resume.html", "contact.html",
         "work/oramas.html", "work/hilo-design.html",
         "work/smile-guard.html", "work/nilah-collective.html"]

# ── icons, drawn in the SF Symbols idiom so there is no icon request ──
ICON = {
 "sun":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.8v2.1M12 19.1v2.1M2.8 12h2.1M19.1 12h2.1M5.5 5.5l1.5 1.5M17 17l1.5 1.5M18.5 5.5 17 7M7 17l-1.5 1.5"/></svg>',
 "story":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 6.6c-2-1.5-4.4-1.9-7-1.4v12.2c2.6-.5 5-.1 7 1.4 2-1.5 4.4-1.9 7-1.4V5.2c-2.6-.5-5-.1-7 1.4z"/><path d="M12 6.6v12.2"/></svg>',
 "work":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="3.2" y="7.2" width="17.6" height="12.6" rx="2.4"/><path d="M8.8 7.2V5.9a1.7 1.7 0 0 1 1.7-1.7h3a1.7 1.7 0 0 1 1.7 1.7v1.3"/><path d="M3.2 12.4h17.6"/></svg>',
 "doc":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13.8 3.4H7.4A2 2 0 0 0 5.4 5.4v13.2a2 2 0 0 0 2 2h9.2a2 2 0 0 0 2-2V8.2z"/><path d="M13.6 3.4v3.9a1 1 0 0 0 1 1h4"/><path d="M8.8 13h6.4M8.8 16.4h4.2"/></svg>',
 "mail":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="2.8" y="5.4" width="18.4" height="13.2" rx="2.4"/><path d="m3.6 7.2 7.3 5.2a2 2 0 0 0 2.2 0l7.3-5.2"/></svg>',
}

# ── one icon per journey stage, drawn in the same line idiom as the nav ──
JOURNEY_ICON = {
 "cap": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4.2 2.6 8.9 12 13.6l9.4-4.7L12 4.2z"/><path d="M6.4 11v4.3c0 1.4 2.5 2.4 5.6 2.4s5.6-1 5.6-2.4V11"/><path d="M21.4 8.9v5"/></svg>',
 "garment": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5.4a1.7 1.7 0 1 1 1.7 1.7c-.95 0-1.7.7-1.7 1.6v.5"/><path d="m12 9.2-8.1 4.7c-.9.5-.6 1.9.5 1.9h15.2c1.1 0 1.4-1.4.5-1.9L12 9.2z"/></svg>',
 "flag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 21V3.4"/><path d="M5.5 4.4h11.2l-2.1 3.6 2.1 3.6H5.5"/></svg>',
 "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m12 2.8 9.2 4.9-9.2 4.9-9.2-4.9L12 2.8z"/><path d="m2.8 12.6 9.2 4.9 9.2-4.9"/><path d="m2.8 17.1 9.2 4.9 9.2-4.9"/></svg>',
}

NAV = [("Story", "index.html"), ("Work", "work.html"), ("Contact", "contact.html")]

CHEV = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="m{d}"/></svg>')


# ═══════════════════════ shared chrome ═══════════════════════
def person_jsonld():
    """Structured data so search engines can read who this is."""
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Karthikeya Gadadhasu",
        "jobTitle": "Product, growth and operations",
        "email": f"mailto:{MAIL}",
        "telephone": PHONE_HREF,
        "address": {"@type": "PostalAddress",
                    "addressLocality": "Hyderabad",
                    "addressRegion": "Telangana",
                    "addressCountry": "IN"},
        "sameAs": [LINKEDIN],
        "alumniOf": {"@type": "CollegeOrUniversity",
                     "name": "Marri Laxman Reddy Institute of Technology"},
        "knowsAbout": ["Product management", "Growth marketing", "Internal platforms",
                       "Operations", "E-commerce"],
    }
    if SITE:
        data["url"] = SITE + "/"
        data["image"] = f"{SITE}/{OG_IMAGE}"
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False) + "</script>")


def head(title, desc, depth=0, path=""):
    up = "../" * depth
    esc_title, esc_desc = html.escape(title), html.escape(desc)

    # Link-preview and canonical tags. Absolute URLs only — relative ones are
    # ignored by every scraper — so they appear only once SITE is filled in.
    share = [f'<meta property="og:title" content="{esc_title}">',
             f'<meta property="og:description" content="{esc_desc}">',
             '<meta property="og:type" content="website">',
             '<meta property="og:locale" content="en_IN">',
             '<meta property="og:site_name" content="Karthikeya Gadadhasu">',
             f'<meta name="twitter:title" content="{esc_title}">',
             f'<meta name="twitter:description" content="{esc_desc}">']
    if SITE:
        page_url = f"{SITE}/{path}" if path and path != "index.html" else f"{SITE}/"
        img = f"{SITE}/{OG_IMAGE}"
        share += [f'<link rel="canonical" href="{page_url}">',
                  f'<meta property="og:url" content="{page_url}">',
                  f'<meta property="og:image" content="{img}">',
                  '<meta property="og:image:width" content="1200">',
                  '<meta property="og:image:height" content="630">',
                  f'<meta property="og:image:alt" content="Karthikeya Gadadhasu — product, growth and operations">',
                  '<meta name="twitter:card" content="summary_large_image">',
                  f'<meta name="twitter:image" content="{img}">']
    else:
        share.append('<meta name="twitter:card" content="summary">')

    structured = person_jsonld() + "\n" if path in ("", "index.html") else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>/* apply the stored appearance before first paint, so there is no flash */
(function(){{try{{var t=localStorage.getItem("theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}}})();</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc_title}</title>
<meta name="description" content="{esc_desc}">
<meta name="author" content="Karthikeya Gadadhasu">
<meta name="theme-color" content="#F5F3EE" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1C201D" media="(prefers-color-scheme: dark)">
{chr(10).join(share)}
<link rel="stylesheet" href="{up}assets/css/style.css?v={ASSET_VERSION}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='%23c34d28'/><text x='50' y='71' font-size='58' font-family='-apple-system,SF Pro Display,system-ui,sans-serif' font-weight='600' fill='%23fff' text-anchor='middle'>K</text></svg>">
<link rel="apple-touch-icon" href="{up}assets/img/apple-touch-icon.png">
<link rel="manifest" href="{up}site.webmanifest">
{structured}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
"""


def nav(depth=0, current=None, resume_label="Résumé", resume_print=False):
    up = "../" * depth
    links = []
    for lbl, href in NAV:
        cur = ' aria-current="page"' if current == href else ""
        links.append(f'<a href="{up}{href}"{cur}>{html.escape(lbl)}</a>')
    if resume_print:
        end = f'<button class="btn btn--sm" data-print hidden>{resume_label}</button>'
    else:
        end = f'<a class="btn btn--sm" href="{up}resume.html">{resume_label}</a>'
    return f"""<header class="nav">
  <div class="nav__in">
    <a class="nav__brand" href="{up}index.html"><span class="brand-mark" aria-hidden="true">KG</span><span class="brand-name">Karthikeya Gadadhasu</span></a>
    <nav class="nav__links" aria-label="Pages">{"".join(links)}</nav>
    <div class="nav__end">
      <button class="iconbtn" data-theme-toggle aria-label="Switch appearance">{ICON['sun']}</button>
      {end}
    </div>
  </div>
</header>
"""


def tabbar(depth=0, current=None):
    up = "../" * depth
    items = [("Story", "index.html", "story"), ("Work", "work.html", "work"),
             ("Résumé", "resume.html", "doc"), ("Contact", "contact.html", "mail")]
    out = []
    for lbl, href, ico in items:
        cur = ' aria-current="page"' if current == href else ""
        out.append(f'<a href="{up}{href}"{cur}>{ICON[ico]}<span>{html.escape(lbl)}</span></a>')
    return '<nav class="tabbar" aria-label="Pages">' + "".join(out) + "</nav>\n"


def footer(depth=0):
    up = "../" * depth
    return f"""<footer class="footer">
  <div class="footer__in">
    <nav aria-label="Footer">
      <a href="{up}index.html">Story</a>
      <a href="{up}work.html">Work</a>
      <a href="{up}resume.html">Résumé</a>
      <a href="{up}contact.html">Contact</a>
      <a href="mailto:{MAIL}">Email</a>
      <a href="{LINKEDIN}" rel="noopener">LinkedIn</a>
    </nav>
    <p>Copyright © {YEAR} Karthikeya Gadadhasu. Hyderabad, India. Updated {UPDATED}.<br>
    Figures are approximate and are company-level results, delivered by teams I was part of.
    They are not mine alone.</p>
  </div>
</footer>
"""


def tail(depth=0, current=None):
    up = "../" * depth
    return (tabbar(depth, current)
            + f'<script src="{up}assets/js/main.js?v={ASSET_VERSION}" defer></script>\n</body>\n</html>\n')


# ═══════════════════════ small builders ══════════════════════
def highlights(rows):
    return '<div class="highlights">' + "".join(
        f"<div><b>{html.escape(v)}</b><span>{html.escape(k)}</span></div>"
        for v, k in rows) + "</div>"


def specs(rows):
    return '<dl class="specs">' + "".join(
        f"<div><dt>{html.escape(k)}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>"


def steps(items):
    return '<ol class="steps">' + "".join(
        f"<li><div><h4>{html.escape(t)}</h4><p>{b}</p></div></li>"
        for t, b in items) + "</ol>"


def plain_list(items):
    """A label/value list that is not a sequence, so it isn't numbered."""
    return '<dl class="specs">' + "".join(
        f"<div><dt>{html.escape(t)}</dt><dd>{b}</dd></div>" for t, b in items) + "</dl>"


def modules(names):
    return (f'<ul class="modules" aria-label="{len(names)} platform modules">' + "".join(
        f'<li class="module">{html.escape(n)}</li>' for n in names) + "</ul>")


def chips(labels):
    return '<ul class="chips" aria-label="Disciplines owned">' + "".join(
        f"<li>{html.escape(l)}</li>" for l in labels) + "</ul>"


def chapter(when, title, paras, extra=""):
    body = "".join(f"<p>{t}</p>" for t in paras)
    return (f'<article class="chapter"><span class="chapter__when">{html.escape(when)}</span>'
            f'<h3>{title}</h3>{body}{extra}</article>')


def pic(stem, w, h, alt, depth=0, small=None, sizes=None, lazy=True):
    up = "../" * depth
    base = f"{up}assets/img/{stem}"
    if small and sizes:
        def srcset(ext):
            return f'srcset="{base}-{small}.{ext} {small}w, {base}.{ext} {w}w" sizes="{sizes}"'
        has_avif = ((OUT / f"assets/img/{stem}-{small}.avif").is_file()
                    and (OUT / f"assets/img/{stem}.avif").is_file())
    else:
        def srcset(ext):
            return f'srcset="{base}.{ext}"'
        has_avif = (OUT / f"assets/img/{stem}.avif").is_file()
    lazy_attr = ' loading="lazy"' if lazy else ""
    # the JPEG fallback gets the same responsive set, so a browser without
    # AVIF or WebP still downloads the small file on a small screen
    img_ss = (f' srcset="{base}-{small}.jpg {small}w, {base}.jpg {w}w" sizes="{sizes}"'
              if small and sizes else "")
    avif_src = f'<source type="image/avif" {srcset("avif")}>' if has_avif else ""
    return ('<picture>'
            f'{avif_src}'
            f'<source type="image/webp" {srcset("webp")}>'
            f'<img src="{base}.jpg"{img_ss} width="{w}" height="{h}" alt="{html.escape(alt)}"'
            f'{lazy_attr} decoding="async"></picture>')


def plates(items, depth=0):
    out = ['<div class="plates">']
    for stem, w, h, alt, cap in items:
        cap_html = f"<figcaption>{html.escape(cap)}</figcaption>" if cap else ""
        out.append("<figure>"
                   + pic(stem, w, h, alt, depth=depth, small=500,
                         sizes="(max-width:734px) 92vw, (max-width:980px) 46vw, 300px")
                   + f"{cap_html}</figure>")
    out.append("</div>")
    return "".join(out)


def shot(depth=0):
    return f"""<figure>
  <div class="shot">
    <div class="shot__bar"><i></i><i></i><i></i><span>Catalogue manager — my tasks</span></div>
    {pic("hilo-system", 1800, 1125,
         "The platform's task view, grouped by department. Client task details are redacted.",
         depth=depth, small=1200, sizes="(max-width:980px) 100vw, 932px")}
  </div>
  <figcaption>A live screen. Task names, owners and dates are redacted.</figcaption>
</figure>"""


# ══════════════════════════ CONTENT ══════════════════════════
# Every figure here is one Karthik stated himself. Nothing inferred.

# Canonical names from the supplied brand list and wordmarks.
BRANDS = [
 "Etniko", "Ande Silks", "Bhasker Micheals", "Zoh Aesthetic Clinic", "Myspeczz",
 "Athidhi Restaurant (USA)", "Kriya Jewellers", "My Lil One", "N Salon", "Nailashes",
 "Reina Multidesigner Store", "Pink Pepper", "Royal Dental", "Whisky Samba",
 "ProVLogic", "Lesinio — The Learning Tree", "Gamology", "Chitralayam Studios",
 "Endaro Mahanubhavulu Women", "Raghukula",
]

# Original logo files are preserved. The four collage marks are framed in CSS.
BRAND_LOGOS = {
 "Hilo Design": "hilo-design-wordmark.png",
 "Bhasker Micheals": "bhasker-micheals.png", "Myspeczz": "myspeczz.png",
 "N Salon": "n-salon.png", "Nailashes": "nailashes.png", "Raghukula": "raghukula.png",
 "Oramas": "oramas.png", "Smile Guard": "smile-guard.png",
 "Nilah Collective": "nilah.png", "Etniko": "etniko.png",
 "Zoh Aesthetic Clinic": "zoh.png", "Athidhi Restaurant (USA)": "athidhi.png",
 "My Lil One": "my-lil-one.png", "Pink Pepper": "pink-pepper.png",
 "Royal Dental": "royal-dental.png", "Whisky Samba": "whisky-samba.png",
 "Lesinio — The Learning Tree": "lesinio.png", "Gamology": "gamology.png",
 "Chitralayam Studios": "chitralayam.png", "Endaro Mahanubhavulu Women": "emw.png",
}
BRAND_CROPS = {
 "Kriya Jewellers": "kriya", "Ande Silks": "ande",
 "Reina Multidesigner Store": "reina", "ProVLogic": "provlogic",
}

# Destinations supplied by the user; campaign/referral parameters removed.
BRAND_LINKS = {
 "Hilo Design": {"Website": "https://hilodesign.co/"},
 "Nilah Collective": {"Website": "https://nilahcollective.com/", "Instagram": "https://www.instagram.com/nilahcollectiveindia/"},
 "Etniko": {"Instagram": "https://www.instagram.com/etniko.in/"},
 "Whisky Samba": {"Instagram": "https://www.instagram.com/whiskysamba/"},
 "Ande Silks": {"Website": "https://andesilk.com/", "Instagram": "https://www.instagram.com/andesilks/"},
 "Bhasker Micheals": {"Instagram": "https://www.instagram.com/bhaskermichealsofficial/"},
 "Zoh Aesthetic Clinic": {"Website": "https://zohaestheticclinic.com/", "Instagram": "https://www.instagram.com/zoh_aestheticclinic/"},
 "Myspeczz": {"Instagram": "https://www.instagram.com/myspeczz/"},
 "Athidhi Restaurant (USA)": {"Instagram": "https://www.instagram.com/athidhinj/"},
 "Kriya Jewellers": {"Instagram": "https://www.instagram.com/kriyajewellers/"},
 "My Lil One": {"Website": "https://www.mylilone.in/collections/all", "Instagram": "https://www.instagram.com/mylilone.in/"},
 "N Salon": {"Instagram": "https://www.instagram.com/nsalon_kokapet/"},
 "Nailashes": {"Instagram": "https://www.instagram.com/nailashes_kokapet/"},
 "Reina Multidesigner Store": {"Website": "https://reina.co.in/", "Instagram": "https://www.instagram.com/reina.hyd/"},
 "Pink Pepper": {"Instagram": "https://www.instagram.com/pinkpepper_simplify_cooking/"},
 "Royal Dental": {"Website": "https://royalimplant.com/", "Instagram": "https://www.instagram.com/royaldentalclinics/"},
 "ProVLogic": {"Website": "https://provlogic.com/", "Instagram": "https://www.instagram.com/provlogic/"},
 "Gamology": {"Website": "https://gamology.in/", "Instagram": "https://www.instagram.com/gamology.in/"},
 "Lesinio — The Learning Tree": {"Website": "https://www.lesinio.com/", "Instagram": "https://www.instagram.com/lesiniolearningtree/"},
}

def brand_links(name):
    destinations = BRAND_LINKS.get(name, {})
    if not destinations:
        return ""
    links = []
    for label, url in destinations.items():
        accessible = (f"Visit {name} website" if label == "Website" else f"{name} on Instagram") + " (opens in a new tab)"
        links.append(f'<a href="{html.escape(url, quote=True)}" target="_blank" '
                     f'rel="noopener noreferrer" aria-label="{html.escape(accessible, quote=True)}">'
                     f'{label} <span aria-hidden="true">↗</span></a>')
    return (f'<div class="brand-links" role="group" aria-label="{html.escape(name, quote=True)} links">'
            + "".join(links) + '</div>')

def brand_logo(name, fallback, depth=0):
    """Decorative logo paired with the visible, accessible brand name."""
    if name in BRAND_LOGOS:
        path = "../" * depth + "assets/img/brands/" + BRAND_LOGOS[name]
        return (f'<span class="brand-logo"><img src="{path}" alt="" '
                'loading="lazy" decoding="async"></span>')
    if name in BRAND_CROPS:
        return (f'<span class="brand-logo"><span class="brand-logo-crop '
                f'brand-logo-crop--{BRAND_CROPS[name]}"></span></span>')
    return html.escape(fallback)


# Listed in the order they appear in the platform's own sidebar.
MODULES_23 = [
 "My Tasks", "Overview", "Catalogue V2", "Design Catalogue", "Inventory",
 "POS", "Marketing", "Production", "Fulfillment", "Delayed Reporting",
 "Collections", "Customers", "Leads CRM", "Fabrics", "Outsource Vendors",
 "Masters", "Returns", "GST", "Finance", "Franchises",
 "AI Chats", "Hiring", "Team Access",
]
assert len(MODULES_23) == 23, len(MODULES_23)

SPINE = [
 ("Lead", "Captured once, from any channel, with the source attached."),
 ("Order", "Confirmed intent becomes a record the floor can act on."),
 ("Production", "Custom tailoring stages, visible without anyone chasing a status."),
 ("Catalogue", "One truth for SKUs, variants and imagery."),
 ("Customer", "The history that makes the next sale cheaper than the first."),
 ("Fulfilment", "Dispatch closes the loop and writes back to the record."),
]

ROLES = ["Product management", "Performance marketing", "Business development",
         "Account management", "Project management", "Hiring",
         "Operations and SOPs", "Content", "E-commerce", "Positioning and pricing"]

# One proof block per role, shown under the ring while the ball rests on
# that role. Same order as ROLES. Each entry is (headline figure, what it
# counts, up to three short stat chips).
PROOF = [
 ("23", "modules, PRDs by me",
  ["Custom tailoring CRM", "19,405 orders", "Mapped tailoring stages"]),
 ("₹1.05 Cr", "of media, run by me",
  ["203.8M impressions", "2.23M clicks", "Tied to calling team"]),
 ("100+", "pitches at Oramas",
  ["20+ client brands", "₹10L+ MRR, from zero", "Pitched founders daily"]),
 (str(len(BRANDS) + 4), "brands worked with",
  ["20+ client accounts", "Direct founder pitching", "Scope, timelines, delivery"]),
 ("20+", "client projects",
  ["Smile Guard AI dental", "Nilah B2B gifting", "User journey wireframes"]),
 ("25+", "person team, from three",
  ["100+ interviews", "Tele-calling team hired", "Lead process written"]),
 ("Agile", "Scrum / Kanban delivery",
  ["Replaced messy Excel", "Trello board sprints", "20+ client accounts"]),
 ("10M+", "organic views",
  ["Wedding Mela, 5 grooms", "12+ sale campaigns", "3 catalogue shoots"]),
 ("~₹7 Cr", "brand revenue, two years",
  ["Raghukula sub-brand GTM", "10+ storefront rebuilds", "Ad leads to studio sales"]),
 ("0 → 1", "Raghukula sub-brand",
  ["Pure silk menswear", "Spotted customer demand", "Full GTM strategy"]),
]
assert len(PROOF) == len(ROLES), (len(PROOF), len(ROLES))


def role_ring():
    """The hero visual: the portrait in the middle, the ten roles as dots on a
    ring around it, each joined to the centre by a spoke, and a ball that
    travels the ring stopping at every role. There are no labels around the
    ring. As the ball goes round, an accent arc fills the track behind it;
    when it lands, the dot pulses and the counter underneath names the role,
    counts its headline figure up from zero and pops in two or three stat
    chips. Geometry is in viewBox units (0-100) so it scales with the
    column. Styles live in style.css under 'Role ring'; the motion is CSS,
    and main.js only animates the digits."""
    import math
    # The dots sit at r=42 of a 100-unit box, so the ring fills the column
    # now that no labels need room around it. The ball in style.css rides the
    # same radius (top: 8% = 50 - 42), and the portrait is 36% wide (r=18),
    # so the spokes start at its edge. The progress arc shares the radius; its
    # dasharray in style.css is that circle's circumference, 2π × 42.
    n, r_ring, r_portrait = len(ROLES), 42, 18
    svg = ['<svg class="ring__svg" viewBox="0 0 100 100" aria-hidden="true" focusable="false">',
           f'<circle class="ring__trackline" cx="50" cy="50" r="{r_ring}"/>',
           f'<circle class="ring__progress" cx="50" cy="50" r="{r_ring}"/>']
    for i in range(n):
        a = math.radians(-90 + 360 * i / n)
        c, s = math.cos(a), math.sin(a)
        x, y = 50 + r_ring * c, 50 + r_ring * s
        # the first role's dot and spoke carry a class so the no-motion and
        # print styles can light them without relying on the inline --i
        first = " ring__first is-active" if i == 0 else ""
        svg.append(f'<line class="ring__spoke{first}" data-index="{i}" style="--i:{i}" x1="{50 + r_portrait * c:.2f}" '
                   f'y1="{50 + r_portrait * s:.2f}" x2="{x:.2f}" y2="{y:.2f}"/>')
        svg.append(f'<g class="ring__node{first}" data-index="{i}" tabindex="0" role="button" aria-label="{i + 1:02d} / {n}: {html.escape(ROLES[i])}">'
                   f'<circle class="ring__hit" cx="{x:.2f}" cy="{y:.2f}" r="6.5" fill="transparent"/>'
                   f'<circle class="ring__pulse" style="--i:{i}" cx="{x:.2f}" cy="{y:.2f}" r="1.7"/>'
                   f'<circle class="ring__dot{first}" style="--i:{i}" cx="{x:.2f}" cy="{y:.2f}" r="1.7"/>'
                   f'</g>')
    svg.append("</svg>")
    portrait = ('<div class="ring__portrait-wrap">'
                '<img class="ring__portrait" src="assets/img/karthikeya-portrait-560.jpg" '
                'srcset="assets/img/karthikeya-portrait-560.jpg 560w, assets/img/karthikeya-portrait.jpg 860w" '
                'sizes="150px" width="560" height="700" alt="Karthikeya Gadadhasu" decoding="async">'
                '<div class="ring__portrait-glow" aria-hidden="true"></div>'
                '</div>')
    proof = []
    for i, (role, (figure, counts, chips_)) in enumerate(zip(ROLES, PROOF)):
        chip_items = "".join(f'<li style="--k:{k}">{html.escape(chip)}</li>' for k, chip in enumerate(chips_))
        active_cls = " is-active" if i == 0 else ""
        proof.append(
            f'<li class="ring__proof-item{active_cls}" data-index="{i}" style="--i:{i}">'
            f'<p class="ring__role"><span class="ring__index">{i + 1:02d} / {n}</span>{html.escape(role)}</p>'
            f'<p class="ring__value"><b>{html.escape(figure)}</b> <span>{html.escape(counts)}</span></p>'
            f'<ul class="ring__chips">{chip_items}</ul>'
            '</li>')
    indicators = "".join(
        f'<button type="button" class="ring__dot-btn{" is-active" if i == 0 else ""}" '
        f'data-index="{i}" aria-label="Role {i+1}: {html.escape(ROLES[i])}"></button>'
        for i in range(n)
    )
    controls = (
        '<div class="ring__controls" aria-label="Role controls">'
        '<button type="button" class="ring__nav-btn ring__nav-btn--prev" aria-label="Previous role">'
        '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>'
        '</button>'
        f'<div class="ring__indicators">{indicators}</div>'
        '<button type="button" class="ring__nav-btn ring__nav-btn--next" aria-label="Next role">'
        '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg>'
        '</button>'
        '<button type="button" class="ring__playpause" aria-label="Pause animation" title="Pause / Play">'
        '<span class="ring__pause-icon"><svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><rect x="6" y="5" width="3.5" height="14" rx="1"/><rect x="14.5" y="5" width="3.5" height="14" rx="1"/></svg></span>'
        '<span class="ring__play-icon" hidden><svg viewBox="0 0 24 24" width="13" height="13" fill="currentColor"><polygon points="7,4 20,12 7,20"/></svg></span>'
        '</button>'
        '</div>'
    )
    return ('<figure class="ring-figure" data-ring-figure><div class="ring" role="img" '
            'aria-label="Ten roles around one person: ' + ", ".join(ROLES) + '">'
            + "".join(svg)
            + '<div class="ring__arm" aria-hidden="true"><span class="ring__ball"></span></div>'
            + portrait
            + '</div><div class="ring__details">'
            + '<ol class="ring__proof" aria-label="What each role produced">'
            + "".join(proof) + '</ol>'
            + controls
            + '</div></figure>')


PLATES = [
 ("oramas-team", 588, 618,
  "Five members of the Oramas team in branded shirts, on site at a brand activation",
  "The team, on site."),
 ("karthikeya-speaking", 372, 498,
  "Karthikeya standing to speak into a microphone at a business meeting",
  ""),
 ("karthikeya-award", 596, 856,
  "Karthikeya receiving an award on stage alongside two other people",
  "Picking up an award."),
]


SKILLS = [
 ("Product and systems",
  "Internal platforms and tools, workflow and systems design, product strategy, "
  "roadmapping, PRDs and delivery, e-commerce (Shopify), AI-assisted products"),
 ("Strategy and business",
  "Growth strategy, go-to-market, pricing and positioning, business development, "
  "pitching and scoping"),
 ("Growth and marketing",
  "Performance marketing, Meta Ads and Google Ads, conversion, campaign and sale "
  "calendars, content and social strategy, lead generation and lead quality"),
 ("Operations and team",
  "Hiring, onboarding, cross-functional coordination, stakeholder management, "
  "process and SOP design, client and account management"),
]


def milestone(year, title, paras):
    body = "".join(f"<p>{t}</p>" for t in paras)
    return (f'<div class="milestone"><span class="milestone__dot" aria-hidden="true"></span>'
            f'<span class="milestone__year">{html.escape(year)}</span>'
            f'<h3>{title}</h3>{body}</div>')


def circles(items, depth=0):
    """The companies, as circles. The same shape as the collection row
    on his own storefront."""
    up = "../" * depth
    out = ['<div class="collection">',
           '<div class="collection__nav" data-coll-nav>'
           '<button type="button" data-coll-prev aria-label="Scroll left">'
           + CHEV.format(d="15 5-7 7 7 7") + "</button>"
           '<button type="button" data-coll-next aria-label="Scroll right">'
           + CHEV.format(d="9 5 7 7-7 7") + "</button></div>",
           '<div class="collection__scroll">']
    for name, mark, tint, href in items:
        style = (f' style="--av-bg:color-mix(in srgb, {tint} 15%, var(--bg-alt))"'
                 if tint else "")
        out.append(f'<a class="coll" href="{up}{href}">'
                   f'<span class="coll__av"{style} aria-hidden="true">{html.escape(mark)}</span>'
                   f'<b>{html.escape(name)}</b></a>')
    out.append("</div></div>")
    return "".join(out)


def brand_id(name):
    """Stable anchors shared by the home brand circles and the work listing."""
    return "brand-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")



def inline_story_photo(stem, w, h, alt, caption, sizes):
    label = f"Open full photo: {html.escape(caption, quote=True)}" if caption else "Open full photo"
    cap_html = f"<figcaption>{html.escape(caption)}</figcaption>" if caption else ""
    return (f'<figure class="inline-story-photo inline-story-photo--{stem}">'
            f'<a href="assets/img/{stem}.jpg" target="_blank" rel="noopener" '
            f'aria-label="{label}">'
            + pic(stem,w,h,alt,small=500,sizes=sizes)
            + f'</a>{cap_html}</figure>')


def build_brand_marquee(depth=0):
    up = "../" * depth
    featured_marquee_brands = [
        "Hilo Design", "Oramas", "Raghukula", "Smile Guard", "Nilah Collective",
        "Chitralayam Studios", "Zoh Aesthetic Clinic", "Athidhi Restaurant (USA)",
        "Pink Pepper", "Royal Dental", "Whisky Samba", "Etniko", "My Lil One",
        "N Salon", "Nailashes", "Gamology", "Lesinio — The Learning Tree"
    ]
    items = []
    for name in featured_marquee_brands:
        filename = BRAND_LOGOS.get(name)
        if filename:
            img_path = f"{up}assets/img/brands/{filename}"
            items.append(f'<div class="marquee-item" title="{html.escape(name)}"><img src="{img_path}" alt="{html.escape(name)}" loading="lazy" decoding="async"></div>')
    
    group_html = "".join(items)
    return (f'<section class="home-marquee" aria-label="Brands worked with">'
            f'<div class="marquee-track">'
            f'<div class="marquee-group">{group_html}</div>'
            f'<div class="marquee-group" aria-hidden="true">{group_html}</div>'
            f'</div></section>')


def build_agency_story():
    stages = [
        ("Win the work", "Business development", "From a conversation to a clear scope.",
         "I pitched founders daily across retail, D2C and healthcare, wrote scopes and looked after the client relationship.",
         ["Understand the brief", "Direct founder pitch", "Stay on it through delivery"],
         ["Pitch", "Scope", "Client"], "100+", "Pitches made"),
        ("Organize delivery", "Agile systems", "Make delivery repeatable.",
         "Replaced initial messy spreadsheets with a structured Trello Scrum/Kanban board, managing sprints across 20+ client accounts.",
         ["Trello Scrum/Kanban", "Sprint tracking", "Client reporting"],
         ["Kanban", "Sprints", "Reporting"], "20+", "Client accounts"),
        ("Build the team", "Hiring and operations", "Scale team operations.",
         "Helped hire and coordinate 25+ designers, video editors and BD executives, keeping daily deliverables on track.",
         ["Work out capacity", "Coordinate deliverables", "Daily team sync"],
         ["Hiring", "Operations", "Handover"], "25+", "People on the team"),
    ]
    out = [f"""<section class="section oramas-build agency-story" id="oramas" aria-labelledby="oramas-title">
<div class="wrap--wide">
  <div class="section-top"><div><p class="section-label">03 / Building Oramas</p>
  <h2 class="headline-sm" id="oramas-title">Oramas, from the first hire.</h2></div>
  <a class="link" href="work/oramas.html">The full story <span aria-hidden="true">↗</span></a></div>
  <div class="agency-intro"><div><p class="eyebrow">From the first employee onward</p>
  <p>It started as the two founders and me. I pitched, then did the delivery for what we won, then wrote down how we did it so other people could. As Oramas grew into tech and marketing work, my part was business development, the delivery process and hiring.</p>
  <p class="agency-instruction">Explore the three parts of that work below.</p></div>
  <figure>{pic("oramas-team",588,618,"The Oramas team on site at a brand activation",small=500,sizes="(max-width:734px) 90vw, 320px")}<figcaption>The team, on site.</figcaption></figure></div>
  <div class="agency-explorer" data-brand-explorer>
  <div class="agency-stages" data-brand-options hidden aria-label="Explore how Oramas developed">"""]
    for i, (title, *_rest) in enumerate(stages):
        out.append(f'<button type="button" class="agency-stage" data-brand-target="agency-stage-{i}" aria-controls="agency-stage-{i}" aria-pressed="{str(i==0).lower()}"><span>0{i+1}</span><b>{title}</b><span aria-hidden="true">↗</span></button>')
    out.append('</div><div class="agency-panels">')
    for i, (title, category, heading, body, actions, nodes, metric, label) in enumerate(stages):
        photo_class = " agency-diagram--photo" if i == 0 else ""
        out.append(f'<article class="agency-panel" id="agency-stage-{i}" data-brand-panel aria-labelledby="agency-title-{i}"><div class="agency-diagram{photo_class}">')
        if i == 0:
            out.append(inline_story_photo("karthikeya-speaking",372,498,"Karthikeya speaking into a microphone at a business meeting","","(max-width:734px) 70vw, 220px"))
        out.append(f'<div class="agency-diagram-content"><p class="eyebrow">{category}</p><ol class="agency-nodes">')
        for j,node in enumerate(nodes):
            out.append(f'<li><span class="node-index">0{j+1}</span><strong>{node}</strong></li>')
        out.append(f'</ol><div class="agency-proof"><b>{metric}</b><span>{label}</span></div></div></div><div class="agency-detail"><p class="eyebrow">What I worked on / 0{i+1}</p><h3 id="agency-title-{i}">{heading}</h3><p>{body}</p><ul>')
        out.extend(f'<li>{action}</li>' for action in actions)
        out.append('</ul></div></article>')
    out.append('</div></div><div class="agency-closing"><div class="agency-outcomes"><p>Where the company grew to</p>'+highlights([("25+","Person team"),("₹10L+","Monthly recurring revenue"),("100+","Pitches made"),("20+","Accounts managed")])+'</div>' + inline_story_photo("karthikeya-award",596,856,"Karthikeya on stage with two people at an award presentation","At an award presentation.","(max-width:734px) 52vw, 200px") + '</div><p class="agency-note">Company-level figures; delivered with the founders and team. The stages describe my work, rather than attributing these results to one activity.</p></div></section>')
    return "\n".join(out)


def build_contribution_directory():
    names = ["Hilo Design", "Oramas", "Smile Guard", "Nilah Collective", *BRANDS]
    cases = {case["name"]:(slug,case) for slug,case in CASES.items()}
    out = ["""<section class="section home-brands contribution-section" id="brands" aria-labelledby="brands-title"><div class="wrap--wide">
<div class="section-top"><div><p class="section-label">04 / The brands</p><h2 class="headline-sm" id="brands-title">Twenty-four brands.<br>Here’s what I did on each.</h2></div><p class="body dim measure">Pick a brand to see my part in it, then visit its website or Instagram.</p></div>
<div class="contribution-explorer" data-brand-explorer>
<div class="directory-options" id="brand-directory" data-brand-options hidden aria-label="Choose a brand to see my contribution">"""]
    for i,name in enumerate(names):
        target="contribution-"+brand_id(name)
        mark="".join(w[0] for w in name.split()[:2])
        out.append(f'<button type="button" class="directory-brand" data-brand-target="{target}" aria-controls="{target}" aria-pressed="{str(i==0).lower()}"><span class="brand-orb" aria-hidden="true">{brand_logo(name,mark)}</span><span class="brand-label">{html.escape(name)}</span></button>')
    out.append('</div><div class="contribution-panels">')
    for name in names:
        target="contribution-"+brand_id(name)
        mark="".join(w[0] for w in name.split()[:2])
        out.append(f'<article class="contribution-panel" id="{target}" data-brand-panel tabindex="-1" aria-labelledby="{target}-title"><div class="contribution-heading"><span class="brand-orb" aria-hidden="true">{brand_logo(name,mark)}</span><div><p class="eyebrow">My contribution</p><h3 id="{target}-title">{html.escape(name)}</h3></div></div>')
        if name in cases:
            slug,case=cases[name]
            out.append(f'<p class="contribution-summary">{html.escape(case["lede"])}</p><ul class="contribution-work">')
            for title,body in case['owned'][:3]:
                out.append(f'<li><h4>{html.escape(title)}</h4><p>{html.escape(body)}</p></li>')
            out.append('</ul><a class="link" href="work/'+slug+'.html">Read the full case study <span aria-hidden="true">↗</span></a>')
        elif name == "Zoh Aesthetic Clinic":
            out.append('<p class="contribution-summary">Performance marketing for clinic lead generation, through Oramas.</p><ul class="contribution-work"><li><h4>Lead quality</h4><p>Ran the ads for clinic appointments and measured them on appointments booked, not on clicks.</p></li></ul><a class="link" href="work.html#'+brand_id(name)+'">See the rest of the growth work <span aria-hidden="true">↗</span></a>')
        else:
            out.append(f'<p class="contribution-summary">One of the brands I worked with through Oramas, mostly on performance marketing and account management.</p><div class="contribution-invite"><h4>Ask me about it.</h4><p>I can walk you through what I did for {html.escape(name)} and what came of it.</p><a class="link" href="mailto:{MAIL}?subject=Work%20at%20{html.escape(name.replace(" ","%20"),quote=True)}">Email me about this <span aria-hidden="true">↗</span></a></div>')
        links=brand_links(name)
        if links:
            out.append('<div class="contribution-destinations"><p class="eyebrow">Explore the brand</p>'+links+'</div>')
        out.append('<a class="directory-return" href="#brand-directory">← Choose another brand</a></article>')
    out.append('</div></div></div></section>')
    return "\n".join(out)


# ═══════════════════════════ HOME ════════════════════════════
def build_home():
    p = [head("Karthikeya Gadadhasu — Founder's Office & Operations",
              "Two years driving early-stage growth, managing and aligning on-the-ground teams, and shaping products from 0 to 1 alongside founders.",
              path="index.html")]
    p.append(nav(current="index.html"))
    p.append('<main id="main" class="home-page">')

    # ── SECTION 1: HERO v2 ──
    p.append(f"""<section class="hero-v2" aria-label="Introduction">
  <div class="hero-v2__copy">
    <div class="avail-pill" aria-label="Currently available">
      <span class="avail-dot" aria-hidden="true"></span>
      Open to Founder's Office roles
    </div>
    <h1 class="hero-v2__h1">Product, growth,<br>and operations<br><em>alongside founders.</em></h1>
    <p class="hero-v2__sub">Two years building systems, running growth, and helping founders move fast — at Hilo Design and Oramas, Hyderabad.</p>
    <div class="hero-v2__actions">
      <a class="btn" href="work.html">See the work <span aria-hidden="true">&#8599;</span></a>
      <a class="link" href="contact.html">Get in touch</a>
    </div>
    <div class="hero-v2__meta" aria-label="Key numbers">
      <div class="hero-v2__meta-item"><b>24+</b><span>Brands worked with</span></div>
      <div class="hero-v2__meta-item"><b>&#8377;1.05 Cr</b><span>Media managed</span></div>
      <div class="hero-v2__meta-item"><b>25+</b><span>Person team built</span></div>
      <div class="hero-v2__meta-item"><b>2 yrs</b><span>In the field</span></div>
    </div>
  </div>
  <div class="hero-v2__visual">
    {role_ring()}
  </div>
</section>""")

    # ── SECTION 2: MARQUEE ──
    p.append(build_brand_marquee())

    # ── SECTION 3: WORK CARDS ──
    p.append(f"""<section class="work-cards" id="work" aria-labelledby="work-cards-title">
  <div class="work-cards__header">
    <div>
      <p class="work-cards__label">01 / The work</p>
      <h2 class="work-cards__h2" id="work-cards-title">Four engagements.<br>Everything I built.</h2>
    </div>
    <a class="link" href="work.html">Full case studies &#8599;</a>
  </div>
  <div class="work-cards__grid">
    <a class="wcard wcard--large" href="work/hilo-design.html" aria-label="Hilo Design case study">
      <div class="wcard__img-wrap">
        <picture>
          <source type="image/avif" srcset="assets/img/hilo-system-1200.avif">
          <source type="image/webp" srcset="assets/img/hilo-system-1200.webp">
          <img class="wcard__img" src="assets/img/hilo-system-1200.jpg" alt="The Hilo Design custom tailoring management platform on screen" loading="lazy" decoding="async">
        </picture>
        <span class="wcard__badge">July 2024 &mdash; Present</span>
      </div>
      <div class="wcard__body">
        <p class="wcard__kicker">Product &middot; Performance Marketing &middot; E-commerce</p>
        <h3 class="wcard__title">Hilo Design &mdash; Where I started.</h3>
        <p class="wcard__desc">Premium menswear, made to order. I wrote the PRDs for the 23-module CRM the business runs on, ran &#8377;1.05 Cr of Meta and Google ads, and launched the Raghukula sub-brand from zero.</p>
        <div class="wcard__stats">
          <div class="wcard__stat"><b>23</b><span>PRD modules by me</span></div>
          <div class="wcard__stat"><b>&#8377;1.05 Cr</b><span>Media managed</span></div>
          <div class="wcard__stat"><b>~&#8377;7 Cr</b><span>Brand revenue, 2 yrs</span></div>
          <div class="wcard__stat"><b>19,405</b><span>Orders on the platform</span></div>
        </div>
        <span class="wcard__link">Read the case study</span>
      </div>
    </a>
    <a class="wcard" href="work/oramas.html" aria-label="Oramas case study">
      <div class="wcard__img-wrap">
        <picture>
          <source type="image/avif" srcset="assets/img/oramas-team-500.avif">
          <source type="image/webp" srcset="assets/img/oramas-team-500.webp">
          <img class="wcard__img" src="assets/img/oramas-team-500.jpg" alt="Five Oramas team members in branded shirts at a brand activation site" loading="lazy" decoding="async">
        </picture>
        <span class="wcard__badge">Late 2024 &mdash; Present</span>
      </div>
      <div class="wcard__body">
        <p class="wcard__kicker">Business Development &middot; Operations &middot; Hiring</p>
        <h3 class="wcard__title">Oramas &mdash; The first hire.</h3>
        <p class="wcard__desc">Tech and marketing agency. I joined as employee one, pitched founders daily, wrote the delivery process, and helped scale to 25+ people and &#8377;10L+ MRR.</p>
        <div class="wcard__stats">
          <div class="wcard__stat"><b>25+</b><span>Person team</span></div>
          <div class="wcard__stat"><b>&#8377;10L+</b><span>MRR, from zero</span></div>
          <div class="wcard__stat"><b>100+</b><span>Pitches made</span></div>
        </div>
        <span class="wcard__link">Read the case study</span>
      </div>
    </a>
    <a class="wcard" href="work/smile-guard.html" aria-label="Smile Guard case study">
      <div class="wcard__img-wrap" style="background:#09a774">
        <picture>
          <source type="image/webp" srcset="assets/img/smile-guard-card.webp">
          <img class="wcard__img wcard__img--contain" src="assets/img/smile-guard-card.png" width="240" height="120" alt="Smile Guard — Every Smile Counts" loading="lazy" decoding="async">
        </picture>
        <span class="wcard__badge">Nov 2025 &mdash; Mar 2026</span>
      </div>
      <div class="wcard__body">
        <p class="wcard__kicker">Product &middot; UX Flows &middot; Pricing</p>
        <h3 class="wcard__title">Smile Guard &mdash; AI dental platform.</h3>
        <p class="wcard__desc">Scoped three surfaces (patient, doctor, admin), reworked the pricing model, and mapped the full E2E patient journey for an AI-powered dental triage startup.</p>
        <div class="wcard__stats">
          <div class="wcard__stat"><b>3</b><span>Surfaces scoped</span></div>
          <div class="wcard__stat"><b>E2E</b><span>Patient journey mapped</span></div>
        </div>
        <span class="wcard__link">Read the case study</span>
      </div>
    </a>
    <a class="wcard" href="work/nilah-collective.html" aria-label="Nilah Collective case study">
      <div class="wcard__img-wrap">
        <img class="wcard__img" src="assets/img/nilah-collective.avif" width="1400" height="933" alt="Nilah Collective custom corporate gifting" loading="lazy" decoding="async">
        <span class="wcard__badge">2024 &mdash; 2025</span>
      </div>
      <div class="wcard__body">
        <p class="wcard__kicker">Growth &middot; Performance Marketing &middot; B2B</p>
        <h3 class="wcard__title">Nilah Collective &mdash; B2B gifting.</h3>
        <p class="wcard__desc">Looks D2C, earns B2B. Ran &#8377;3L of ads to find the corporate buyer who places orders worth 100x the retail customer. &#8377;1 Cr+ in orders followed.</p>
        <div class="wcard__stats">
          <div class="wcard__stat"><b>&#8377;3L</b><span>Ad budget</span></div>
          <div class="wcard__stat"><b>&#8377;1 Cr+</b><span>In orders that followed</span></div>
        </div>
        <span class="wcard__link">Read the case study</span>
      </div>
    </a>
  </div>
</section>""")

    # ── SECTION 4: PROOF STRIP ──
    p.append("""<section class="proof-strip" aria-label="Key results">
  <div class="proof-strip__in">
    <div class="proof-strip__quote">
      <p>&#8220;From writing the first PRD to pitching the hundredth founder &#8212; two years of doing the work before it had a name.&#8221;</p>
      <cite>Karthikeya Gadadhasu &middot; Hyderabad, India</cite>
    </div>
    <div class="proof-strip__metrics" role="list" aria-label="Headline results">
      <div class="proof-strip__metric" role="listitem"><b>&#8377;7 Cr</b><span>Brand revenue, Hilo Design</span></div>
      <div class="proof-strip__metric" role="listitem"><b>203M</b><span>Ad impressions managed</span></div>
      <div class="proof-strip__metric" role="listitem"><b>25+</b><span>Person team at Oramas</span></div>
      <div class="proof-strip__metric" role="listitem"><b>24+</b><span>Brands worked on</span></div>
    </div>
  </div>
</section>""")

    # ── SECTION 5: ABOUT ──
    p.append(f"""<section class="home-about" id="about" aria-labelledby="about-title">
  <div class="home-about__in">
    <div class="home-about__img-stack" aria-hidden="true">
      <div class="home-about__img-main">
        <picture>
          <source type="image/avif" srcset="assets/img/karthikeya-portrait-560.avif">
          <source type="image/webp" srcset="assets/img/karthikeya-portrait-560.webp">
          <img src="assets/img/karthikeya-portrait-560.jpg" alt="Karthikeya Gadadhasu" width="560" height="700" loading="lazy" decoding="async">
        </picture>
      </div>
      <div class="home-about__img-inset">
        <picture>
          <source type="image/avif" srcset="assets/img/karthikeya-award-500.avif">
          <source type="image/webp" srcset="assets/img/karthikeya-award-500.webp">
          <img src="assets/img/karthikeya-award-500.jpg" alt="Karthikeya receiving an award on stage" loading="lazy" decoding="async">
        </picture>
      </div>
    </div>
    <div class="home-about__copy">
      <p class="home-about__label">02 / Background</p>
      <h2 class="home-about__h2" id="about-title">Started in college.<br>Built in <em>the field.</em></h2>
      <p class="home-about__body">CS grad who spent two years building the systems, running the ads, pitching the clients, and hiring the people &#8212; at a menswear brand and a marketing agency, both in Hyderabad.</p>
      <p class="home-about__body">Not a generalist who does a bit of everything. A generalist who goes all the way into each thing.</p>
      <ul class="home-about__timeline" aria-label="Career timeline">
        <li class="home-about__tl-item">
          <span class="home-about__tl-year">2021&ndash;2024</span>
          <div><div class="home-about__tl-role">CS + E-Cell VP</div><div class="home-about__tl-where">MLRIT, Hyderabad</div></div>
        </li>
        <li class="home-about__tl-item">
          <span class="home-about__tl-year">Jul 2024</span>
          <div><div class="home-about__tl-role">Product Intern &rarr; Full-time</div><div class="home-about__tl-where">Hilo Design</div></div>
        </li>
        <li class="home-about__tl-item">
          <span class="home-about__tl-year">Late 2024</span>
          <div><div class="home-about__tl-role">First Employee</div><div class="home-about__tl-where">Oramas (25+ person team)</div></div>
        </li>
        <li class="home-about__tl-item">
          <span class="home-about__tl-year">2025&ndash;2026</span>
          <div><div class="home-about__tl-role">Product Consulting</div><div class="home-about__tl-where">Smile Guard &middot; Nilah Collective</div></div>
        </li>
      </ul>
      <div class="actions">
        <a class="btn" href="resume.html">View my r&eacute;sum&eacute; <span aria-hidden="true">&#8599;</span></a>
        <a class="link" href="work.html">See the work</a>
      </div>
    </div>
  </div>
</section>""")

    # ── SECTION 6: SKILLS ──
    skill_icons = [
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10m8 10V4m8 16v-7M2 20h20"/><path d="m3 7 6-4 6 6 6-4"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><path d="M14 6h4v4M6 14v4h4M10 6h4m4 4v4M6 10v4m4 4h4"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17 9 11l4 4 8-10M15 5h6v6"/><path d="M3 21h18"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6m3 9v-2a6 6 0 0 0-2-4.5"/></svg>',
    ]
    skills_data = [
        ("01", "Product &amp; Systems", "PRDs, workflows, internal platform design, roadmapping, e-commerce (Shopify), AI-assisted products.", "23-module CRM built"),
        ("02", "Growth &amp; Marketing", "Meta Ads and Google Ads, campaign calendars, conversion, lead generation and lead quality, content strategy.", "&#8377;1.05 Cr media run"),
        ("03", "Business Dev", "Founder pitching, scoping, B2B account management, go-to-market, pricing and positioning.", "100+ pitches at Oramas"),
        ("04", "Operations &amp; Team", "Hiring, onboarding, Scrum/Kanban delivery, SOP design, cross-functional coordination.", "Scaled team to 25+"),
    ]
    skill_blocks = []
    for icon, (num, title, body, metric) in zip(skill_icons, skills_data):
        skill_blocks.append(
            f'<div class="skill-block">' +
            f'<div class="skill-block__icon" aria-hidden="true">{icon}</div>' +
            f'<p class="skill-block__num">{num}</p>' +
            f'<h3 class="skill-block__title">{title}</h3>' +
            f'<p class="skill-block__body">{body}</p>' +
            f'<div class="skill-block__metric">{html.escape(metric)}</div>' +
            '</div>'
        )
    p.append(
        '<section class="home-skills" id="skills" aria-labelledby="skills-title">' +
        '<div class="home-skills__header">' +
        '<div>' +
        '<p class="home-skills__label">03 / What I bring</p>' +
        '<h2 class="home-skills__h2" id="skills-title">Four areas.<br>All the way in.</h2>' +
        '</div>' +
        '<figure class="media-intro-photo">' +
        '<a href="assets/img/karthikeya-media.jpg" target="_blank" rel="noopener" aria-label="Open full photo of Karthikeya speaking to the media">' +
        '<picture><source type="image/webp" srcset="assets/img/karthikeya-media-400.webp 400w, assets/img/karthikeya-media.webp 727w" sizes="170px">' +
        '<img src="assets/img/karthikeya-media-400.jpg" width="727" height="1280" alt="Karthikeya speaking to reporters holding microphones" loading="lazy" decoding="async"></picture></a>' +
        '<figcaption>Speaking to the media.</figcaption></figure>' +
        '</div>' +
        f'<div class="home-skills__grid">{"".join(skill_blocks)}</div>' +
        '</section>'
    )

    # ── SECTION 7: AGENCY STORY ──
    p.append(build_agency_story())

    # ── SECTION 8: BRAND DIRECTORY ──
    p.append(build_contribution_directory())

    # ── SECTION 9: CLOSE ──
    p.append(f"""<section class="section" id="contact" aria-labelledby="home-contact-title">
  <div class="home-close">
    <div>
      <p class="home-close__label">04 / What's next</p>
      <h2 class="home-close__h2" id="home-contact-title">Looking for a<br>Founder's Office<br><em>or growth role.</em></h2>
      <p class="home-close__sub">Full-time, Hyderabad or remote. I want to work with a founder or team where the work is real and the pace is fast.</p>
    </div>
    <div class="home-close__details">
      <a class="home-close__detail" href="mailto:{MAIL}">
        <span class="home-close__dlabel">Email</span>
        <span class="home-close__dvalue">{MAIL}</span>
        <span class="home-close__darrow" aria-hidden="true">&#8599;</span>
      </a>
      <a class="home-close__detail" href="tel:{PHONE_HREF}">
        <span class="home-close__dlabel">Phone</span>
        <span class="home-close__dvalue">{PHONE}</span>
        <span class="home-close__darrow" aria-hidden="true">&#8599;</span>
      </a>
      <a class="home-close__detail" href="{LINKEDIN}" rel="noopener">
        <span class="home-close__dlabel">LinkedIn</span>
        <span class="home-close__dvalue">Karthikeya Gadadhasu</span>
        <span class="home-close__darrow" aria-hidden="true">&#8599;</span>
      </a>
      <a class="home-close__detail" href="resume.html">
        <span class="home-close__dlabel">R&eacute;sum&eacute;</span>
        <span class="home-close__dvalue">View or download PDF</span>
        <span class="home-close__darrow" aria-hidden="true">&#8599;</span>
      </a>
    </div>
  </div>
</section>""")

    p.append("</main>")
    p.append(footer())
    p.append(tail(current="index.html"))
    return "\n".join(p)

# ═══════════════════════════ WORK ════════════════════════════
ENGAGEMENTS = [
  dict(slug="oramas", name="Oramas", mark="OR", tint="#0071E3",
       sector="Tech and marketing agency", when="2024 — Present",
       href="work/oramas.html",
       tile="The agency I joined as its first employee. It's a 25+ person team now.",
       line="I was the first employee. Two years later it's a 25+ person team. I did the "
            "pitching early on, wrote the delivery process, and helped with the hiring.",
       out=[("25+", "Person team"), ("₹10L+", "MRR, from zero"),
            ("100+", "Pitches made"), ("20+", "Client accounts")]),
  dict(slug="hilo-design", name="Hilo Design", mark="HD", tint="#C9852F",
       sector="Premium menswear, made to order", when="July 2024 — Present",
       href="work/hilo-design.html",
       tile="Where I started, as a product intern. I wrote the PRDs for the system it runs "
            "on, and I run the ad account and the sale calendar.",
       line="Everything is made to order, so production is the whole business. I wrote the "
            "PRDs for the system it now runs on, and I run the storefront, the ad account and "
            "the sale calendar.",
       out=[("23", "Modules, PRDs by me"), ("₹1.05 Cr", "Media run"),
            ("~₹7 Cr", "Brand revenue, two years"), ("19,405", "Orders on the platform")]),
  dict(slug="smile-guard", name="Smile Guard", mark="SG", tint="#2BA89A",
       sector="AI dental platform", when="Nov 2025 — Mar 2026",
       href="work/smile-guard.html",
       tile="An AI platform that reads a scan of your teeth and puts a doctor on the other "
            "end of it. Three surfaces, one patient.",
       line="An AI platform that reads a scan of your teeth, tells you what's wrong, and puts "
            "a doctor on the other end of it. Three surfaces, one patient, one small team.",
       out=[("3", "Surfaces scoped"), ("1", "Pricing model reworked"),
            ("E2E", "Patient journey mapped")]),
  dict(slug="nilah-collective", name="Nilah Collective", mark="NC", tint="#8E6BD0",
       sector="Custom gifting, business to business", when="2024 — 2025",
       href="work/nilah-collective.html",
       tile="A gifting brand that looks direct-to-consumer and earns business-to-business, on "
            "a budget with no room to miss.",
       line="It looks direct-to-consumer and earns business-to-business. The job was finding "
            "the buyer who places one order worth a hundred of the others.",
       out=[("₹3L", "Ad budget"), ("₹1 Cr+", "In orders that followed"),
            ("B2B", "Where the volume sat")]),
  dict(slug=None, name=f"{len(BRANDS)} more brands", mark=f"+{len(BRANDS)}", tint=None,
       sector="Through Oramas", when="2024 — 2026", href=None, tile="",
       line="The rest of the brands I worked with through Oramas, across healthcare, beauty, "
            "jewellery, food, events and retail.",
       out=[(str(len(BRANDS)), "More brands"), ("100+", "Pitches in total"),
            ("20+", "Client accounts")],
       jobs=[("Growth strategy",
              "Where each brand should compete, what it should be known for, and which lever "
              "to put budget behind first."),
             ("Performance marketing",
              "In the ad accounts. The clearest result was clinic lead generation for Zoh "
              "Aesthetic Clinic, measured on appointments booked."),
             ("E-commerce",
              "Storefronts, and the path from first click to a completed order."),
             ("Content strategy",
              "What got made, for whom, and how often."),
             ("Websites and SEO",
              "Site, search and branding for a restaurant brand, end to end.")],
       brands=True),
]

# Responsibilities group documented work; these are not formal job titles.
WORK_RESPONSIBILITIES = [
 ("performance-marketing", "Performance Marketing", "Acquisition, lead quality and campaigns connected to the business.", [("oramas",[2]),("hilo-design",[4]),("smile-guard",[5]),("nilah-collective",[2])]),
 ("product-management", "Product Management", "Business flows, requirements and product delivery with founders, designers and developers.", [("hilo-design",[0,2]),("smile-guard",[0,1])]),
 ("project-management", "Project Management", "Scope, timelines, coordination and sequencing work through delivery.", [("oramas",[1,5]),("hilo-design",[0]),("smile-guard",[0,1])]),
 ("hiring", "Hiring & Team Building", "Building the team and the processes that help people do their work.", [("oramas",[4]),("hilo-design",[6])]),
 ("business-development", "Business Development", "Pitches, client relationships and carrying new business into delivery.", [("oramas",[0,1])]),
 ("strategy", "Strategy & Positioning", "Defining the audience, the proposition and where to focus the business.", [("nilah-collective",[1]),("smile-guard",[2,3])]),
 ("creative-direction", "Creative Direction", "Shaping concepts, shoots and the creative work around the brand.", [("hilo-design",[7]),("oramas",[3]),("smile-guard",[1])]),
 ("account-management", "Account Management", "Looking after client context, scope, timelines and the ongoing relationship.", [("oramas",[1])]),
 ("delivery-systems", "Delivery Systems & Operations", "Processes, tracking and internal systems that make work repeatable.", [("oramas",[5]),("hilo-design",[0,2])]),
 ("marketing", "Marketing & Content", "Content production, campaign planning and the work that brings a brand to market.", [("oramas",[3]),("hilo-design",[5]),("smile-guard",[5])]),
 ("ecommerce", "E-commerce & Websites", "Storefronts and the journey from an enquiry to a purchase or qualified brief.", [("hilo-design",[3]),("nilah-collective",[0])]),
 ("user-experience", "User Experience & Adoption", "Making software work for the people who need to use it.", [("hilo-design",[1]),("smile-guard",[4])]),
 ("pricing", "Pricing & Commercial Strategy", "Connecting product plans and positioning to how customers buy.", [("smile-guard",[3]),("nilah-collective",[1])]),
]


WORK_GROUPS = [
 ("product-projects", "Product & Projects", "From understanding the business to coordinating the product and making it usable.", ["product-management", "project-management", "ecommerce", "user-experience"], ["Product management", "Project management", "User experience & adoption", "Websites & e-commerce"]),
 ("growth-marketing", "Growth & Marketing", "Campaigns, content and creative work connected to acquisition and growth.", ["performance-marketing", "marketing", "creative-direction"], ["Performance marketing", "Content", "Campaigns", "Creative direction"]),
 ("business-clients", "Business & Clients", "Winning work and looking after the relationship as it moves into delivery.", ["business-development", "account-management"], ["Business development", "Account management"]),
 ("strategy-commercial", "Strategy & Commercial", "Choosing the audience, the positioning and how the business earns.", ["strategy", "pricing"], ["Positioning", "Growth strategy", "Pricing"]),
 ("people-hiring", "People & Hiring", "Building teams around the work the business needs to deliver.", ["hiring"], ["Recruitment", "Onboarding", "Team building"]),
 ("systems-operations", "Systems & Operations", "Making day-to-day work visible, repeatable and easier to coordinate.", ["delivery-systems"], ["SOPs", "Tracking", "Reporting", "Delivery systems"]),
]


def grouped_work():
    responsibilities = {row[0]:row[3] for row in WORK_RESPONSIBILITIES}
    for slug,name,description,members,labels in WORK_GROUPS:
        companies = {}
        for member in members:
            for company,indices in responsibilities[member]:
                selected = companies.setdefault(company, [])
                for index in indices:
                    if index not in selected:
                        selected.append(index)
        yield slug,name,description,list(companies.items())


WORK_ROLES = list(grouped_work())
WORK_GROUP_LABELS = {row[0]:row[4] for row in WORK_GROUPS}


def build_work_roles():
    out = ['<section class="section--tight wrap--wide work-role-view" id="work-role-view" data-work-view="roles" aria-label="Work by responsibility"><div class="role-explorer" data-brand-explorer><div class="role-selector" id="role-directory" data-brand-options hidden aria-label="Choose a responsibility group"><p class="eyebrow">Six areas of work</p>']
    for i,(slug,name,desc,items) in enumerate(WORK_ROLES):
        out.append(f'<button type="button" class="role-choice" data-brand-target="role-{slug}" aria-controls="role-{slug}" aria-pressed="{str(i==0).lower()}"><span>{name}</span><small>{len(items):02d}</small></button>')
    out.append('</div><div class="role-results">')
    for slug,name,desc,items in WORK_ROLES:
        out.append(f'<article class="role-result" id="role-{slug}" data-brand-panel tabindex="-1" aria-labelledby="role-title-{slug}"><div class="role-heading"><p class="eyebrow">By responsibility / {len(items)} '+('companies' if len(items)>1 else 'company')+f'</p><h2 id="role-title-{slug}">{name}</h2><p>{desc}</p></div>' + chips(WORK_GROUP_LABELS[slug]).replace('class="chips"', 'class="chips role-scope-tags"') + '<div class="role-case-grid">')
        for case_slug,indices in items:
            case=CASES[case_slug]
            idx=next(i for i,e in enumerate(ENGAGEMENTS) if e['slug']==case_slug)
            when=ENGAGEMENTS[idx]['when']
            out.append(f'<article class="role-case"><div class="role-company"><span class="brand-orb" aria-hidden="true">{brand_logo(case["name"],case["name"][:2])}</span><div><h3>{html.escape(case["name"])}</h3><p>{html.escape(when)}</p></div></div><ul>')
            for n in indices:
                title,body=case['owned'][n]
                out.append(f'<li><h4>{html.escape(title)}</h4><p>{html.escape(body)}</p></li>')
            out.append(f'</ul><div class="role-case-actions"><a href="work/{case_slug}.html">Read case study <span aria-hidden="true">↗</span></a><button type="button" data-company-target="{idx}" hidden>View company <span aria-hidden="true">→</span></button></div></article>')
        out.append('</div><a class="role-return" href="#role-directory">← Choose another group</a></article>')
    out.append('</div></div></section>')
    return "\n".join(out)


def build_work():
    p = [head("Work — Karthikeya Gadadhasu",
              "Hilo Design, Oramas, and the client work that came through Oramas: Smile Guard, "
              "Nilah Collective and twenty more brands.", path="work.html")]
    p.append(nav(current="work.html"))
    p.append('<main id="main" class="work-page">')
    p.append('<noscript><style>.work-page .entry{display:block!important}.work-page .entry+.entry{margin-top:64px}</style></noscript>')
    p.append("""<section class="hero wrap work-top">
  <h1 class="headline-xl">The work.</h1>
  <p class="work-sub">Pick a company, then what I did there. Hilo Design is where I started.
    Oramas is the agency I joined three months later. The rest came through Oramas.</p>
</section>""")

    p.append('<div class="wrap work-switch-row"><div class="work-view-switch" role="group" aria-label="Browse work by" hidden><button type="button" data-work-mode="company" aria-controls="work-company-view" aria-pressed="true">By company</button><button type="button" data-work-mode="roles" aria-controls="work-role-view" aria-pressed="false">By responsibility</button></div></div>')
    p.append('<div id="work-company-view" data-work-view="company" aria-label="Work by company">')
    p.append('<section class="section--tight wrap--wide"><div class="picker">')
    for i, e in enumerate(ENGAGEMENTS):
        chk = " checked" if i == 0 else ""
        p.append(f'<input type="radio" name="engagement" id="eng{i}" '
                 f'aria-label="{html.escape(e["name"])}"{chk}>')

    p.append('<div class="collection">')
    p.append('<div class="collection__nav" data-coll-nav>'
             '<button type="button" data-coll-prev aria-label="Scroll companies left">'
             + CHEV.format(d="15 5-7 7 7 7") + "</button>"
             '<button type="button" data-coll-next aria-label="Scroll companies right">'
             + CHEV.format(d="9 5 7 7-7 7") + "</button></div>")
    p.append('<div class="collection__scroll">')
    for i, e in enumerate(ENGAGEMENTS):
        tint = (f' style="--av-bg:color-mix(in srgb, {e["tint"]} 15%, var(--bg-alt))"'
                if e.get("tint") else "")
        p.append(f'<label class="coll" for="eng{i}">'
                 f'<span class="coll__av"{tint} aria-hidden="true">{brand_logo(e["name"], e["mark"])}</span>'
                 f'<b>{html.escape(e["name"])}</b></label>')
    p.append("</div></div>")

    p.append('<div class="entries">')
    for idx, e in enumerate(ENGAGEMENTS):
        jobs = e.get("jobs") or CASES[e["slug"]]["owned"]
        go = (f'<a class="link" href="{e["href"]}">Read the full case study</a>'
              if e.get("href") else "")
        brands = ""
        if e.get("brands"):
            brand_items = []
            for name in BRANDS:
                mark = "".join(word[0] for word in name.split()[:2]).upper()
                brand_items.append(f'<li id="{brand_id(name)}"><span class="brand-orb" aria-hidden="true">'
                                   + brand_logo(name, mark) + f'</span><h3>{html.escape(name)}</h3>'
                                   + brand_links(name) + '</li>')
            brands = '<ul class="work-brand-directory" aria-label="Other brands">' + "".join(brand_items) + '</ul>'

        radios, chipels, details = [], [], []
        for j, (t, body) in enumerate(jobs):
            chk = " checked" if j == 0 else ""
            radios.append(f'<input type="radio" name="job{idx}" id="job{idx}-{j}" '
                          f'aria-label="{html.escape(t)}"{chk}>')
            chipels.append(f'<label class="jobchip" for="job{idx}-{j}">{html.escape(t)}</label>')
            details.append(f'<div class="jobdetail"><p>{body}</p></div>')

        p.append(f"""<article class="entry">
  <header class="entry__head">
    <h2 class="entry__name">{html.escape(e['name'])}</h2>
    <p class="entry__meta">{html.escape(e['sector'])} <span aria-hidden="true">·</span> {html.escape(e['when'])}</p>
    <p class="entry__line">{html.escape(e['line'])}</p>
  </header>
  <section class="jobs entry__block" aria-label="What I did at {html.escape(e['name'], quote=True)}">
    <h3 class="entry__label">What I did there</h3>
    {"".join(radios)}
    <div class="jobchips">{"".join(chipels)}</div>
    <div class="jobdetails">{"".join(details)}</div>
  </section>
  <section class="entry__block" aria-label="Outcomes at {html.escape(e['name'], quote=True)}">
    <h3 class="entry__label">What came of it</h3>
    {highlights(e['out'])}
  </section>
  <div class="entry__foot">{go}{brand_links(e["name"])}</div>
  {brands}
</article>""")
    p.append("</div></div></section>")
    p.append("</div>")
    p.append(build_work_roles())
    p.append("</main>")
    p.append(footer())
    p.append(tail(current="work.html"))
    return "\n".join(p)


# ═════════════════════════ CONTACT ═══════════════════════════
def build_contact():
    p = [head("Contact — Karthikeya Gadadhasu",
              "Get in touch with Karthikeya Gadadhasu. Hyderabad, India. Open to full-time "
              "work and consulting engagements.", path="contact.html")]
    p.append(nav(current="contact.html"))
    p.append('<main id="main" class="contact-page">')
    p.append(f"""<section class="hero wrap center">
  <h1 class="headline-xl">Get in touch.</h1>
  <p class="intro dim measure" style="margin-top:20px">Open to a full-time role, and to
    consulting on product, growth or operations for a small business.</p>
  <div class="actions" style="margin-top:28px">
    <a class="btn" href="mailto:{MAIL}">Email me</a>
    <a class="link" href="{LINKEDIN}" rel="noopener">LinkedIn</a>
  </div>
  <div style="margin-top:clamp(36px,5vw,54px);max-width:560px;margin-inline:auto;text-align:left">
    {specs([("Location", "Hyderabad, India"),
            ("Email", f'<a href="mailto:{MAIL}">{MAIL}</a>'),
            ("Phone", f'<a href="tel:{PHONE_HREF}">{PHONE}</a>'),
            ("Availability", "Full-time or consulting, here or remote")])}
  </div>
</section>""")
    p.append("""<section class="section section--alt"><div class="wrap--wide">
  <div class="tiles">
    <a class="tile" href="index.html">
      <span class="tile__kicker">Story</span>
      <h3>How I got here</h3>
      <p>College, a menswear brand that makes to order, and the agency I was the first
        employee of.</p>
      <span class="link">Read the story</span></a>
    <a class="tile" href="work.html">
      <span class="tile__kicker">Work</span>
      <h3>What I did, and where</h3>
      <p>Two companies, the client work that came through them, and my part in each.</p>
      <span class="link">See the work</span></a>
    <a class="tile" href="resume.html">
      <span class="tile__kicker">Résumé</span>
      <h3>The full record</h3>
      <p>Experience, client work, achievements and education. Printable to PDF.</p>
      <span class="link">Open the résumé</span></a>
  </div>
</div></section>""")
    p.append("</main>")
    p.append(footer())
    p.append(tail(current="contact.html"))
    return "\n".join(p)


# ══════════════════════════ VERIFIED DATA ════════════════════════════
# Pulled from the live ad accounts and the platform's own database.
# Monthly figures: Meta Ads + Google Ads, July 2024 (first month) onward.
# Totals quoted elsewhere come from the account-level query, so they differ
# from the sum of these rounded months by a few rupees.
SPEND_MONTHS = [
 ("2024|7",227463,0),("2024|8",175996,0),("2024|9",233840,0),("2024|10",660499,46931),
 ("2024|11",454703,84057),("2024|12",229711,65774),("2025|1",414425,113424),
 ("2025|2",216220,97637),("2025|3",354431,43755),("2025|4",264385,68263),
 ("2025|5",308353,78939),("2025|6",356478,69724),("2025|7",434659,79393),
 ("2025|8",419387,16339),("2025|9",436964,72498),("2025|10",322517,111037),
 ("2025|11",227651,23084),("2025|12",181979,68039),("2026|1",364857,98603),
 ("2026|2",263080,75698),("2026|3",229419,41644),("2026|4",274980,34818),
 ("2026|5",249285,28878),("2026|6",345947,64934),("2026|7",298266,88344),
 ("2026|8",211627,93331),("2026|9",247741,98034),("2026|10",279775,159096),
]

# Live row counts, read from the platform database.
PLATFORM = {"orders": 19405, "line_items": 27684, "customers": 32233,
            "leads": 11913, "interactions": 44813, "products": 2348,
            "people": 38, "tables": 251}

MONTH_ABBR = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _lakh(n):
    return f"{n / 100000:.1f}"


def spend_chart():
    """Monthly media spend, stacked by channel.

    Inline SVG, no script and no library. Each segment carries a <title> so
    the browser shows its value on hover, and the full series is available as
    a table underneath for screen readers and for anyone who wants the numbers.
    Colours are validated for colour-vision deficiency in both appearances.
    """
    W, H = 780, 290
    L, R, T, B = 50, 10, 24, 44          # plot margins
    pw, ph = W - L - R, H - T - B
    peak = max(m + g for _, m, g in SPEND_MONTHS)
    top = 750000                          # ₹7.5L, a round ceiling above the peak
    n = len(SPEND_MONTHS)
    slot = pw / n
    bw = slot * 0.64

    def y(v):
        return T + ph - (v / top) * ph

    out = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" '
           'aria-label="Monthly media spend from July 2024 to October 2026, '
           'split between Meta Ads and Google Ads. Spend peaks at about seven '
           'lakh rupees in October 2024 and then settles between two and four '
           'and a half lakh a month." preserveAspectRatio="xMidYMid meet">']

    # recessive gridlines + y scale, in rupee lakhs
    for v in range(0, top + 1, 150000):
        gy = round(y(v), 1)
        out.append(f'<line class="chart__grid" x1="{L}" x2="{W - R}" y1="{gy}" y2="{gy}"/>')
        out.append(f'<text class="chart__ytick" x="{L - 9}" y="{gy + 4}" '
                   f'text-anchor="end">{"₹" + _lakh(v) + "L" if v else "0"}</text>')

    # stacked bars: Meta on the baseline, Google above it, 2px gap between
    for i, (ym, meta, goog) in enumerate(SPEND_MONTHS):
        yr, mo = ym.split("|")
        x = round(L + i * slot + (slot - bw) / 2, 1)
        label = f"{MONTH_ABBR[int(mo)]} {yr} · Meta ₹{meta:,} · Google ₹{goog:,} · total ₹{meta + goog:,}"
        mh = (meta / top) * ph
        out.append(f'<g class="chart__bar"><title>{label}</title>')
        out.append(f'<rect class="chart__seg chart__seg--meta" x="{x}" y="{round(y(meta), 1)}" '
                   f'width="{bw:.1f}" height="{max(mh, 1):.1f}" rx="2"/>')
        if goog:
            gh = (goog / top) * ph
            out.append(f'<rect class="chart__seg chart__seg--goog" x="{x}" '
                       f'y="{round(y(meta + goog), 1):.1f}" width="{bw:.1f}" '
                       f'height="{max(gh - 2, 1):.1f}" rx="2"/>')
        out.append("</g>")

    # year dividers and labels, instead of 28 crowded month ticks
    for i, (ym, _, _) in enumerate(SPEND_MONTHS):
        yr, mo = ym.split("|")
        if mo == "1" or i == 0:
            x = round(L + i * slot, 1)
            if i:
                out.append(f'<line class="chart__year" x1="{x}" x2="{x}" y1="{T}" y2="{T + ph}"/>')
            out.append(f'<text class="chart__xtick" x="{x + 4}" y="{T + ph + 18}">{yr}</text>')
    out.append(f'<text class="chart__xtick chart__xtick--end" x="{W - R}" y="{T + ph + 18}" '
               'text-anchor="end">Oct 2026</text>')

    # one direct label, on the peak only — never a number on every bar
    pi = max(range(n), key=lambda i: SPEND_MONTHS[i][1] + SPEND_MONTHS[i][2])
    px = L + pi * slot + slot / 2
    out.append(f'<text class="chart__peak" x="{px + 6}" y="{round(y(peak) - 8, 1)}">'
               f'₹{_lakh(peak)}L · Diwali</text>')
    out.append("</svg>")

    legend = ('<div class="chart__legend"><span class="chart__key chart__key--meta">Meta Ads</span>'
              '<span class="chart__key chart__key--goog">Google Ads</span></div>')

    rows = "".join(
        f"<tr><th scope=\"row\">{MONTH_ABBR[int(ym.split('|')[1])]} {ym.split('|')[0]}</th>"
        f"<td>₹{m:,}</td><td>₹{g:,}</td><td>₹{m + g:,}</td></tr>"
        for ym, m, g in SPEND_MONTHS)
    table = ('<details class="chart__data"><summary>See the monthly figures</summary>'
             '<div class="chart__scroll"><table><caption>Media spend by month, '
             'July 2024 to October 2026</caption><thead><tr><th scope="col">Month</th>'
             '<th scope="col">Meta</th><th scope="col">Google</th>'
             '<th scope="col">Total</th></tr></thead><tbody>' + rows
             + "</tbody></table></div></details>")

    return ('<figure class="chart-fig"><figcaption class="chart__title">'
            'Media spend, month by month</figcaption>' + legend
            + '<div class="chart__plot">' + "".join(out) + "</div>" + table + "</figure>")


# The 23 modules, grouped onto the spine they serve. Counts are live rows.
SPINE_MAP = [
 ("Lead", "11,913 leads", ["Leads CRM", "Marketing"]),
 ("Order", "19,405 orders", ["POS", "Delayed Reporting"]),
 ("Production", "1,664 line events", ["Production", "Outsource Vendors", "Fabrics"]),
 ("Catalogue", "2,348 products", ["Catalogue V2", "Design Catalogue", "Collections", "Inventory"]),
 ("Customer", "32,233 records", ["Customers", "Franchises"]),
 ("Fulfilment", "27,684 line items", ["Fulfillment", "Returns"]),
]
SPINE_UNDER = ["My Tasks", "Overview", "Masters", "GST",
               "Finance", "Hiring", "Team Access", "AI Chats"]

# The map and the module list describe the same platform. If someone edits one
# and forgets the other, the build stops rather than publishing a contradiction.
_mapped = [m for _, _, mods in SPINE_MAP for m in mods] + SPINE_UNDER
assert sorted(_mapped) == sorted(MODULES_23), (
    "system map and MODULES_23 disagree: "
    f"{sorted(set(_mapped) ^ set(MODULES_23))}")


def system_map():
    """The platform as a map rather than a list: six stages of the spine,
    the modules that serve each, and what each stage actually holds."""
    stages = []
    for i, (stage, count, mods) in enumerate(SPINE_MAP, 1):
        chips = "".join(f"<li>{html.escape(m)}</li>" for m in mods)
        stages.append(
            f'<li class="smap__stage"><span class="smap__step" aria-hidden="true">{i:02d}</span>'
            f'<h4>{html.escape(stage)}</h4><p class="smap__count">{html.escape(count)}</p>'
            f'<ul class="smap__mods">{chips}</ul></li>')
    under = "".join(f"<li>{html.escape(m)}</li>" for m in SPINE_UNDER)
    return (
        '<figure class="smap"><figcaption class="smap__title">'
        'One continuous spine, and the 23 modules that serve it</figcaption>'
        '<ol class="smap__row">' + "".join(stages) + "</ol>"
        '<div class="smap__under"><p class="smap__under-label">Running underneath, '
        'across every stage</p><ul class="smap__mods smap__mods--wide">' + under + "</ul></div>"
        '<p class="smap__note">Live counts from the platform database, October 2026. '
        '251 tables in all.</p></figure>')


def verified_stats():
    """The volumes, as tiles. No chart — these are magnitudes, not a series."""
    tiles = [("₹1.05 Cr", "Media managed", "Meta and Google, July 2024 onward"),
             ("203.8M", "Impressions", "2.23M clicks, ₹4.71 blended"),
             ("19,405", "Orders", "27,684 line items through production"),
             ("32,233", "Customer records", "11,913 leads, 44,813 logged interactions"),
             ("251", "Database tables", "up from 89 in May 2026"),
             ("38", "People in the system", "daily, across the floor and the office")]
    return ('<div class="vstats">' + "".join(
        f'<div class="vstat"><b>{html.escape(a)}</b><span>{html.escape(b)}</span>'
        f'<small>{html.escape(c)}</small></div>' for a, b, c in tiles) + "</div>")


# ═══════════════════════ CASE STUDIES ════════════════════════
CASES = {
"oramas": dict(
  title="Oramas — case study",
  desc="First employee at a content, performance and tech agency, grown to a 25+ person team "
       "across 20+ brands at ₹10L+ monthly recurring revenue.",
  name="Oramas",
  kicker="Tech and marketing agency",
  lede="I was the first employee. Two years later it's a 25+ person team running content, "
       "performance and product for 20+ brands.",
  meta=[("Role", "First employee"), ("Timeline", "2024 — Present"),
        ("Surface", "Business development, performance, product, hiring"),
        ("Scale", "25+ people, 20+ brands")],
  context=["Oramas was started by one of Hilo Design's founders about three months after I "
           "joined Hilo. It began as content and performance marketing and grew into a full "
           "tech-and-marketing shop that builds websites and apps as well as campaigns.",
           "I was the first person in it, which in practice meant there was no job "
           "description. Whatever the agency needed to be able to do next was the thing I "
           "was doing that month."],
  owned=[("Business development",
          "100+ pitches across D2C, healthcare, beauty, jewellery, events and retail. When "
          "one converted, I stayed on the account through delivery."),
         ("Account management",
          "Key account manager on the brands I brought in: scope, timelines, cross-team "
          "coordination and the client relationship."),
         ("Performance marketing",
          "I ran the ad accounts myself: acquisition and lead generation."),
         ("Content and production",
          "Content strategy and shoots in the early days, until there was a team to hand "
          "them to."),
         ("Hiring",
          "Helped with hiring as the team grew from the founders and me to 25+, including "
          "photographers, models and freelancers."),
         ("Delivery systems",
          "Wrote the SOPs, set up the tracking, and put the client reporting in place.")],
  showsystem=False,
  call=[("Situation", "Real demand and no delivery layer. Everything that worked, worked "
         "because a specific person remembered to do it."),
        ("Options", "Keep selling and hire ahead of the mess, or slow the intake down and "
         "build the process first."),
        ("What we did", "Both, in the same quarter. Sell, then write the SOP for whatever was "
         "just sold, so the second time it ran without me."),
        ("Why it held", "The person who made the promise was the person who had to keep it, "
         "so the SOPs got written instead of put off.")],
  pull=None,
  extra=("How it grew", "Three phases, each one forced by the last.",
         [("Do everything", "Content, shoots, ad accounts, decks and delivery, because there "
           "was nobody else to do them."),
          ("Write it down", "SOPs, tracking and client reporting, so the work stopped "
           "depending on who happened to remember it."),
          ("Hand it over", "Hiring for the work we had written down, up to 25+ people "
           "including freelancers.")]),
  out=[("25+", "People, from the founding stage"), ("20+", "Brands managed"),
       ("100+", "Pitches made"), ("₹10L+", "Monthly recurring revenue")],
  nxt=("hilo-design.html", "Hilo Design — the operating system, and the growth on top of it")),

"hilo-design": dict(
  title="Hilo Design — case study",
  desc="Product, platform, performance and growth for a premium make-to-order menswear brand: "
       "a 23-module platform carrying 19,405 orders, and ₹1.05 Cr of media over two years.",
  name="Hilo Design",
  kicker="Premium menswear, made to order",
  lede="A premium menswear brand that makes everything to order, so production is the whole "
       "business. I joined as a product intern and mapped how it ran. Two years on, I write "
       "the PRDs for the platform it works in, and I run the storefront, the ad account and "
       "the sale calendar.",
  meta=[("Role", "Product intern, then product and growth"), ("Timeline", "July 2024 — Present"),
        ("Surface", "Product, platform, e-commerce, performance, campaigns, hiring"),
        ("Live", '<a href="https://hilodesign.co" rel="noopener">hilodesign.co</a>')],
  context=["I joined in July 2024, straight out of college, as a product intern. Hilo Design "
           "sells premium menswear and makes to order, so nothing ships from a shelf — every "
           "sale starts a production run, and production is where the business strained.",
           "It ran on WhatsApp, paper and memory. The same order was re-entered at three "
           "points. My first three months were order management and fulfilment, which is how "
           "you find out how much of a company is held together by one person's recall."],
  owned=[("The internal platform",
          "23 modules across lead, order, production, catalogue, customer and fulfilment "
          "management, plus the company's own task, SOP and approvals layer. It is the system "
          "the business runs on today: 38 people work in it, and it carries 19,405 orders, "
          "32,233 customer records and 11,913 leads. I wrote the PRDs and sat between the "
          "founder, the designer, the developer and the floor. The design was the designer's "
          "and the build was the developer's; my job was to make sure what got built was what "
          "the floor needed."),
         ("Adoption",
          "The hardest part by a distance. Most of the people who had to use it had never "
          "worked inside software, so every screen was built for someone with no software "
          "background, and I rolled it out in person until it was the default."),
         ("An internal CRM",
          "So lead and customer data stopped living in spreadsheets and in people's heads."),
         ("The storefront",
          "The Shopify storefront, end to end: content, conversion, design and development. "
          "Rebuilt more than ten times in two years as the brand's positioning moved."),
         ("Performance marketing",
          "₹1.05 crore of media over two years, ₹86.8L on Meta and ₹18.2L on Google, run by "
          "me in the account. 203.8M impressions, 2.23M clicks, ₹4.71 a click blended. Most "
          "of the daily work is with the tele-calling and stylist teams on appointment "
          "bookings and lead quality."),
         ("The sale calendar",
          "Six campaigns a year, twelve or thirteen so far: Wedding Mela, the Summer Sale, "
          "Fit Check Bro for Rakhi, Dasara and Diwali. For Wedding Mela we put five grooms "
          "on the street in full kit and let people film them; the clips got 10M+ organic "
          "views."),
         ("Hiring the tele-calling team",
          "Interviewed 100+ people to hire three or four tele-callers, then wrote the "
          "lead-quality process they work to."),
         ("Catalogue shoots",
          "Coordinated three catalogue photoshoots with production houses."),
         ("What's next",
          "An AI stylist app that recommends by measurement and body type. I'm doing the "
          "product and design; a partner agency is building it. Alongside it, an "
          "unlimited-catalogue system for testing new ranges in public. Both in development.")],
  showsystem=True,
  call=[("Situation", "Orders were re-entered at three points, status lived in people's "
         "heads, and the staff who would have to adopt any system had never worked inside "
         "software."),
        ("Options", "Buy an off-the-shelf ERP and fight the adoption battle, or design a "
         "lighter system shaped around how the floor already worked."),
        ("What we did", "Built the spine ourselves and designed every screen for someone "
         "with no software background. Then I rolled it out in person until it became the "
         "default."),
        ("Why it held", "It removed a step instead of adding one. Adoption came from the "
         "system being faster than the workaround it replaced, not from anyone being told "
         "to use it.")],
  pull=None,
  extra=("Performance marketing, three attempts",
         "The channel didn't work until the third structure. Each failure said what to try next.",
         [("Sell from the ad", "Ran straight for sales. Premium make-to-order has too long a "
           "consideration window to close in one click."),
          ("Collect leads", "Moved to lead generation. Volume arrived and quality didn't, "
           "until the tele-calling team and the quality process existed to work it."),
          ("Forms, on our own ground", "Website forms tied to the stylist and appointment "
           "flow, so an ad buys an appointment. It is also why most revenue closes offline: "
           "the website books the visit, the store makes the sale.")]),
  out=[("23", "Modules, PRDs by me"), ("₹1.05 Cr", "Media run"),
       ("~₹7 Cr", "Brand revenue, two years"), ("19,405", "Orders on the platform"),
       ("10M+", "Organic views, Wedding Mela"), ("32,233", "Customer records")],
  nxt=("smile-guard.html", "Smile Guard — an AI dental platform, in three seats")),

"smile-guard": dict(
  title="Smile Guard — case study",
  desc="Product management across three surfaces, plus positioning, pricing and performance "
       "marketing, for an AI dental platform that routes patients to a doctor on a subscription.",
  name="Smile Guard",
  kicker="AI dental platform",
  lede="An AI platform that reads a scan of your teeth, tells you what's wrong, and puts a "
       "doctor on the other end of it. Three surfaces, one patient, one small team.",
  meta=[("Role", "Product and marketing, via Oramas"), ("Timeline", "Nov 2025 — Mar 2026"),
        ("Surface", "Product, positioning, pricing, performance"),
        ("Scope", "Mobile app, user panel, admin panel")],
  context=["Smile Guard analyses a scan of your teeth, tells you what the issues are, and "
           "connects you to a doctor who can act on it, on a subscription. That sits between "
           "consumer health and clinical software, and has to convince two audiences with "
           "different incentives — patients who want reassurance, doctors who want workflow.",
           "The founders had the clinical thinking. I came in through Oramas to help with the "
           "product structure, the pricing and the marketing, for five months."],
  owned=[("Product, across three surfaces",
          "The consumer mobile app, the user panel and the admin panel — requirements, flows, "
          "and the order they would be built in."),
         ("Ideation and design direction",
          "Worked the concept through with the founders and the design team, and stayed with "
          "it into development."),
         ("Positioning",
          "Worked with the founders on what the product is for and which audience it speaks "
          "to first."),
         ("Subscription and pricing",
          "Reworked the subscription plan around how the platform actually gets used."),
         ("The patient journey",
          "Mapped end to end, from the AI oral scan through to the handoff to a doctor."),
         ("Marketing",
          "Content production through Oramas, and performance marketing where we tested a "
          "few approaches against real numbers.")],
  showsystem=False,
  call=[("Situation", "Three surfaces, one small team, and pressure to show progress on all "
         "three fronts at once."),
        ("Options", "Build thin versions of all three in parallel to keep every stakeholder "
         "visible, or sequence them and accept that two audiences wait."),
        ("What I argued for", "Sequence against the patient journey. Consumer first, because "
         "the scan creates the relationship and the data the other two need; doctor second, "
         "where the clinical value lands; admin last, to scale what's proven."),
        ("Why it held", "Because the order followed the patient's path, nobody read it as "
         "their team being deprioritised.")],
  pull=None,
  extra=("The sequence",
         "Consumer, doctor and admin aren't three roadmaps. They're one patient journey seen "
         "from three seats.",
         [("Consumer", "The scan, and the entry point. Establishes the patient relationship "
           "and the data everything else depends on."),
          ("Doctor", "Only worth building once patients are arriving. Where clinical value "
           "and retention are created."),
          ("Admin", "The control layer. Scales what the first two prove.")]),
  out=[("3", "Surfaces scoped and sequenced"), ("1", "Pricing model reworked"),
       ("E2E", "Patient journey mapped, scan to doctor")],
  nxt=("nilah-collective.html", "Nilah Collective — ₹3L of spend into ₹1 Cr+ of B2B gifting")),

"nilah-collective": dict(
  title="Nilah Collective — case study",
  desc="Storefront, growth strategy and performance marketing for a custom business-to-business "
       "gifting brand: ₹3L of ad spend, and ₹1 Cr+ of bulk orders from the enquiries it brought.",
  name="Nilah Collective",
  kicker="Custom gifting, business to business",
  lede="A gifting brand that sells like direct-to-consumer and earns like business-to-business. "
       "The job was to find the buyer who places one order worth a hundred of the others.",
  meta=[("Role", "Growth and e-commerce, via Oramas"), ("Timeline", "2024 — 2025"),
        ("Surface", "Growth strategy, Shopify build, performance marketing"),
        ("Live", '<a href="https://nilahcollective.com" rel="noopener">nilahcollective.com</a>')],
  context=["Nilah Collective builds custom gifting to order. It looks like a direct-to-consumer "
           "brand and behaves like a business-to-business one: the volume sits in corporate and "
           "bulk orders built to a brief, not in single purchases.",
           "That changes what an advert is for. A consumer campaign optimised for cheap "
           "conversions will find the wrong buyer, very efficiently, until the budget is gone."],
  owned=[("The storefront",
          "Built the Shopify site end to end — structure, content and the path from first "
          "enquiry through to a brief someone can quote against."),
         ("Growth strategy",
          "Where the brand should compete, what it should be known for, and which levers to "
          "put budget behind first. Worked out with the founder."),
         ("Performance marketing",
          "In the account, targeting the corporate buyer rather than the gift-shopper, on a "
          "deliberately small budget.")],
  showsystem=False,
  call=[("Situation", "A small budget, and a product whose real customer places one order "
         "worth a hundred retail ones."),
        ("Options", "Run consumer gifting campaigns and take the volume that comes, or spend "
         "narrowly on the corporate buyer and accept far fewer conversions."),
        ("What I argued for", "Optimise for the enquiry, not the sale. Fewer and more "
         "expensive leads, qualified on the brief."),
        ("Why it held", "At a ₹3L budget there was no room to buy reach. The arithmetic only "
         "worked if a single converted enquiry paid for the whole quarter, and the first few "
         "did.")],
  pull=None,
  extra=None,
  out=[("₹3L", "Ad budget"), ("₹1 Cr+", "In orders that followed"),
       ("B2B", "Where the volume actually sat")],
  nxt=("oramas.html", "Oramas — first employee to a 25+ person team")),
}


def build_case(slug, c):
    p = [head(c["title"] + " — Karthikeya Gadadhasu", c["desc"], depth=1,
              path=f"work/{slug}.html")]
    p.append(nav(depth=1, current="work.html"))
    p.append('<main id="main" class="case-page">')

    case_number = {"oramas": "01", "hilo-design": "02", "smile-guard": "03", "nilah-collective": "04"}[slug]
    p.append(f"""<section class="hero case-hero wrap center">
  <p class="case-index">Selected work / {case_number}</p>
  <p class="eyebrow">{html.escape(c['kicker'])}</p>
  <h1 class="headline-xl">{html.escape(c['name'])}</h1>
  <p class="intro dim measure-lg" style="margin-top:20px">{html.escape(c['lede'])}</p>
  <div class="actions" style="margin-top:24px">
    <a class="link" href="../work.html">All work</a>
  </div>
{brand_links(c["name"])}
</section>""")

    if slug == "oramas":
        p.append('<figure class="case-cover case-cover--oramas wrap--wide">'
                 + pic("oramas-team", 588, 618,
                       "Five members of the Oramas team in branded shirts, on site at a brand activation",
                       depth=1, lazy=False)
                 + '<figcaption>The Oramas team, on site.</figcaption></figure>')
    elif slug == "hilo-design":
        p.append('<figure class="case-cover case-cover--hilo wrap--wide">'
                 + pic("hilo-system", 1800, 1125,
                       "The platform's task view, grouped by department. Client task details are redacted.",
                       depth=1, small=1200, sizes="(max-width:980px) 94vw, 1200px", lazy=False)
                 + '<figcaption>A live screen. Task names, owners and dates are redacted.</figcaption></figure>')

    p.append('<section class="section section--alt"><div class="wrap">'
             + highlights(c["out"]) + "</div></section>")

    p.append('<section class="section"><div class="wrap">'
             '<h2 class="headline-sm">The context</h2>'
             + "".join(f'<p class="body-lg dim measure-lg" style="margin-top:18px">{html.escape(t)}</p>'
                       for t in c["context"])
             + f'<div style="margin-top:clamp(34px,4.5vw,48px)">{specs(c["meta"])}</div>'
             "</div></section>")

    p.append('<section class="section section--alt"><div class="wrap">'
             '<h2 class="headline-sm">What I did</h2>'
             f'<div style="margin-top:clamp(24px,3vw,34px)">{plain_list(c["owned"])}</div>'
             "</div></section>")

    if c["showsystem"]:
        p.append(f"""<section class="section"><div class="wrap">
  <h2 class="headline-sm">The system</h2>
  <p class="body-lg dim measure-lg" style="margin-top:18px">The business ran on messages, paper
    and memory. The same order was re-entered at three different points.</p>
  <div style="margin-top:clamp(28px,3.6vw,40px)">{shot(depth=1)}</div>
  <div style="margin-top:clamp(34px,4.5vw,52px)">{system_map()}</div>
</div></section>""")
        p.append('<section class="section section--alt"><div class="wrap">'
                 '<h2 class="headline-sm">What it holds</h2>'
                 '<p class="body-lg dim measure-lg" style="margin-top:18px">Everything below '
                 'is read from the live systems: the platform database and the ad accounts. '
                 'These are the brand\'s numbers; my part in them is described above.</p>'
                 '<div style="margin-top:clamp(30px,4vw,44px)">' + verified_stats()
                 + "</div></div></section>")
        p.append('<section class="section"><div class="wrap">'
                 '<h2 class="headline-sm">The ad account, month by month</h2>'
                 '<p class="body-lg dim measure-lg" style="margin-top:18px">The first Diwali ran '
                 'hottest — ₹7.1L in October 2024, the biggest month the account has had, and the '
                 'month Google joined as a second line. After that it settled into a rhythm '
                 'between ₹2.5L and ₹5.4L, heavier around the sale calendar and quieter in '
                 'between.</p>'
                 '<div style="margin-top:clamp(30px,4vw,44px)">' + spend_chart()
                 + "</div></div></section>")

    pull = (f'<p class="pull" style="margin-top:clamp(40px,5vw,60px)">{html.escape(c["pull"])}</p>'
            if c.get("pull") else "")
    p.append('<section class="section section--alt"><div class="wrap">'
             '<h2 class="headline-sm">The decision, and my part in it</h2>'
             f'<div style="margin-top:clamp(24px,3vw,34px)">{plain_list(c["call"])}</div>'
             + pull +
             "</div></section>")

    if c["extra"]:
        t, intro, phases = c["extra"]
        p.append(f'<section class="section"><div class="wrap">'
                 f'<h2 class="headline-sm">{html.escape(t)}</h2>'
                 f'<p class="body-lg dim measure-lg" style="margin-top:18px">{html.escape(intro)}</p>'
                 f'<div style="margin-top:clamp(26px,3.4vw,38px)">{steps(phases)}</div>'
                 "</div></section>")

    nh, nt = c["nxt"]
    p.append(f'<section class="section--tight wrap--wide">'
             f'<a class="nextup" href="{nh}"><small>Next case study</small>'
             f'<b>{html.escape(nt)}</b></a></section>')

    p.append("</main>")
    p.append(footer(depth=1))
    p.append(tail(depth=1, current="work.html"))
    return "\n".join(p)


# ═══════════════════════════ RÉSUMÉ ══════════════════════════
def build_resume():
    p = [head("Résumé — Karthikeya Gadadhasu",
              "Résumé of Karthikeya Gadadhasu. Product, growth, systems and operations. "
              "Hyderabad, India.", path="resume.html")]
    p.append(nav(current=None, resume_label="Save as PDF", resume_print=True))
    p.append('<main id="main" class="resume-page"><div class="section wrap"><div class="cv">')
    p.append(f"""<header style="padding-bottom:clamp(26px,3.4vw,38px)">
  <h1 class="headline">Karthikeya Gadadhasu</h1>
  <p class="intro dim" style="margin-top:12px">Founder’s Office · Product and Operations</p>
  <div class="cv__head">
    <span>Hyderabad, India</span>
    <a href="tel:{PHONE_HREF}">{PHONE}</a>
    <a href="mailto:{MAIL}">{MAIL}</a>
    <a href="{LINKEDIN}" rel="noopener">linkedin.com/in/karthikeya-gadadhasu</a>
  </div>
</header>""")

    p.append("""<section><h2>Profile</h2>
<p class="body dim">Two years in Founder’s Office, product and operations, working directly alongside founders. At Hilo Design, mapped the complex custom tailoring chain into PRDs for an integrated custom CRM. At Oramas, was the first employee, pitching founders daily and establishing an agile Scrum/Kanban delivery workflow as the team grew to 25+ people and 20+ client brands.</p></section>""")

    p.append('<section><h2>Core competencies</h2><div class="skills">' + "".join(
        f"<div><h3>{html.escape(k)}</h3><p>{html.escape(v)}</p></div>" for k, v in SKILLS)
        + "</div></section>")

    p.append("""<section><h2>Experience</h2>
<div class="era">
  <div class="era__when">2024 — Present</div>
  <div>
    <h3>First employee: business development, delivery and operations</h3>
    <p class="era__org">Oramas — content, performance and tech agency, Hyderabad</p>
    <ul>
      <li>Joined as the first employee. The team grew from the founders and me to 25+ people including photographers, models and freelancers; I helped with the hiring.</li>
      <li>Worked directly with the founders across business development, marketing, product, technology and day-to-day operations.</li>
      <li>Made 100+ pitches in the first year, across fashion, D2C, healthcare, beauty, jewellery, events and retail. The agency's client list grew to 20+ brands.</li>
      <li>Key account and project manager on the brands I brought in: scope, timelines, cross-team coordination and the client relationship.</li>
      <li>Ran performance marketing in the ad accounts myself, and content strategy and production in the early days.</li>
      <li>Wrote the SOPs, tracking and client reporting the team works to. The agency reached ₹10L+ in monthly recurring revenue.</li>
    </ul>
  </div>
</div>
<div class="era">
  <div class="era__when">July 2024 — Present</div>
  <div>
    <h3>Product intern, then product and growth</h3>
    <p class="era__org">Hilo Design — premium make-to-order menswear, Hyderabad</p>
    <ul>
      <li>Joined as a product intern straight out of college; the first three months were order management and fulfilment for a business running on WhatsApp, paper and memory.</li>
      <li>Wrote the requirements for a 23-module internal platform spanning lead, order, production, catalogue, customer and fulfilment management, plus tasks, SOPs and approvals. It is now the brand's live operating system, used daily by 38 people and carrying 19,405 orders, 32,233 customer records and 11,913 leads.</li>
      <li>Coordinated between the founder, designer, developer, and tailoring staff, and rolled the platform out in person to staff with no prior software experience.</li>
      <li>Set up an internal CRM so lead and customer data stopped living in spreadsheets.</li>
      <li>Run the Shopify storefront: content, conversion, design and development. Rebuilt more than ten times in two years as the positioning moved.</li>
      <li>Run the ad account: ₹1.05 crore of media across Meta and Google over two years, 203.8M impressions and 2.23M clicks. The brand did roughly ₹7 Cr of revenue over those two financial years (about ₹3 Cr in FY2024 and ₹4 Cr in FY2025), most of it closing in store through stylists.</li>
      <li>Plan and run six sale campaigns a year, twelve or thirteen so far: Wedding Mela, the Summer Sale, Fit Check Bro for Rakhi, Dasara and Diwali. For Wedding Mela we put five grooms on the street in full kit; the clips got 10M+ organic views.</li>
      <li>Interviewed 100+ candidates to hire the tele-calling team, and wrote the lead-quality process they work to.</li>
      <li>Coordinated three catalogue photoshoots with production houses.</li>
      <li>Currently doing product and design for an AI stylist app that recommends by measurement and body type, built by a partner agency, and for an unlimited-catalogue system. Both in development.</li>
    </ul>
  </div>
</div></section>""")

    clients = [
      ("Smile Guard — AI dental platform", "Nov 2025 — Mar 2026",
       ["Product management across three surfaces — consumer mobile app, user panel and admin panel — including requirements, flows and build order.",
        "Worked with the founders on positioning, and reworked the subscription and pricing model.",
        "Mapped the patient journey end to end, from AI oral scan through to doctor handoff.",
        "Ran content production and performance marketing for the brand through Oramas."]),
      ("Nilah Collective — custom business-to-business gifting", "2024 — 2025",
       ["Built the Shopify storefront, and worked out the growth strategy with the founder.",
        "Ran performance marketing aimed at corporate buyers rather than retail gift-shoppers.",
        "Ran ads on roughly ₹3L of budget; the enquiries they brought led to ₹1 Cr+ in bulk orders."]),
    ]
    p.append('<section><h2>Selected client work, via Oramas</h2>')
    for n, w, bul in clients:
        p.append(f'<div class="era"><div class="era__when">{html.escape(w)}</div>'
                 f'<div><h3>{html.escape(n)}</h3><ul>'
                 + "".join(f"<li>{html.escape(b)}</li>" for b in bul) + "</ul></div></div>")
    p.append(f"""<div class="era">
  <div class="era__when">{len(BRANDS)} brands</div>
  <div><h3>Additional client portfolio</h3>
  <p class="body-sm dim">{html.escape(", ".join(BRANDS))}.</p></div></div></section>""")

    p.append("""<section><h2>Key achievements</h2><ul class="bullets">
<li>Wrote the requirements for the 23-module platform a make-to-order menswear brand runs on. It is live, used daily by 38 people, and carries 19,405 orders.</li>
<li>First employee at Oramas, which grew to a 25+ person team at ₹10L+ monthly recurring revenue in two years.</li>
<li>Ran ₹1.05 crore of media across Meta and Google for Hilo Design over two years.</li>
<li>₹3L of ads for Nilah Collective brought in enquiries that closed ₹1 Cr+ of bulk orders.</li>
<li>Part of the team behind Wedding Mela, which put five grooms on the street and got 10M+ organic views.</li>
<li>Started the Entrepreneurship Cell at college and served as Vice President; Best Entrepreneurship Idea, 2024.</li>
</ul></section>""")

    p.append("""<section><h2>Education</h2>
<div class="era">
  <div class="era__when">2021 — 2024</div>
  <div><h3>B.Tech, Computer Science and Information Technology</h3>
  <p class="era__org">Marri Laxman Reddy Institute of Technology, Hyderabad</p>
  <ul><li>Founder and Vice President, Entrepreneurship Cell: events, teams, sponsorship and social.</li>
      <li>Best Entrepreneurship Idea Award, 2024.</li></ul></div>
</div></section>""")

    p.append("""<section><h2>Tools</h2>
<p class="body dim">Notion, Trello, Shopify, Google Analytics (GA4), Meta Ads Manager,
Google Ads Manager, Figma.</p></section>""")

    p.append("</div></div></main>")
    p.append(footer())
    p.append(tail(current="resume.html"))
    return "\n".join(p)


# ═══════════════════════ side files ══════════════════════════
def webmanifest():
    return json.dumps({
        "name": "Karthikeya Gadadhasu", "short_name": "Karthikeya",
        "start_url": "/", "display": "standalone",
        "background_color": "#F5F3EE", "theme_color": "#F5F3EE",
        "icons": [{"src": "/assets/img/apple-touch-icon.png",
                   "sizes": "180x180", "type": "image/png"}],
    }, indent=2)


def robots_txt():
    lines = ["User-agent: *", "Allow: /"]
    if SITE:
        lines += ["", f"Sitemap: {SITE}/sitemap.xml"]
    return "\n".join(lines) + "\n"


def sitemap_xml():
    if not SITE:
        return None          # relative sitemaps are meaningless to a crawler
    urls = "".join(
        f"<url><loc>{SITE}/{'' if p == 'index.html' else p}</loc>"
        f"<priority>{'1.0' if p == 'index.html' else '0.7'}</priority></url>"
        for p in PAGES)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + urls + "</urlset>\n")


def build_404():
    p = [head("Page not found — Karthikeya Gadadhasu",
              "That page doesn't exist. Head back to the story, the work or the résumé.",
              path="404.html")]
    p.append(nav(current=None))
    p.append("""<main id="main"><section class="hero wrap center">
  <p class="eyebrow">404</p>
  <h1 class="headline-xl">That page doesn’t exist.</h1>
  <p class="intro dim measure" style="margin-top:20px">The link may be old, or mistyped.
    Everything on the site is one of these four.</p>
  <div class="actions" style="margin-top:28px">
    <a class="btn" href="index.html">Back to the story</a>
    <a class="link" href="work.html">See the work</a>
  </div>
</section></main>""")
    p.append(footer())
    p.append(tail(current=None))
    return "\n".join(p)


def side_files():
    """Non-page files the published site needs. {relative path: text}."""
    files = {"site.webmanifest": webmanifest(), "robots.txt": robots_txt()}
    sm = sitemap_xml()
    if sm:
        files["sitemap.xml"] = sm
    return files


# ═══════════════════════════ WRITE ═══════════════════════════
def main():
    (OUT / "work").mkdir(exist_ok=True)
    written = []

    def put(path, text):
        path.write_text(text, encoding="utf-8")
        written.append((str(path.relative_to(OUT)), len(text.encode())))

    put(OUT / "index.html", build_home())
    put(OUT / "work.html", build_work())
    put(OUT / "contact.html", build_contact())
    put(OUT / "resume.html", build_resume())
    for slug, c in CASES.items():
        put(OUT / "work" / f"{slug}.html", build_case(slug, c))
    put(OUT / "404.html", build_404())
    for name, text in side_files().items():
        put(OUT / name, text)

    for name, size in written:
        print(f"  {name:34} {size / 1024:6.1f} KB")
    print(f"\n{len(written)} files built")
    if not SITE:
        print("\n  ⚠  SITE is empty in build.py — link previews, canonical URLs and the\n"
              "     sitemap stay off until you set it to the live domain.")


if __name__ == "__main__":
    main()
