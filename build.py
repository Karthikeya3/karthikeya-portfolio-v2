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
import pathlib, html, hashlib, re

OUT = pathlib.Path(__file__).parent
ASSET_VERSION = hashlib.sha256(
    (OUT / "assets/css/style.css").read_bytes()
    + (OUT / "assets/js/main.js").read_bytes()
).hexdigest()[:12]

MAIL = "karthikgadadhasu1@gmail.com"
PHONE = "+91 63036 93144"
PHONE_HREF = "+916303693144"
LINKEDIN = "https://www.linkedin.com/in/karthikeya-gadadhasu"
YEAR = 2026
UPDATED = "October 2026"   # shown in the footer; bump it when you change the site

# ── icons, drawn in the SF Symbols idiom so there is no icon request ──
ICON = {
 "sun":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2.8v2.1M12 19.1v2.1M2.8 12h2.1M19.1 12h2.1M5.5 5.5l1.5 1.5M17 17l1.5 1.5M18.5 5.5 17 7M7 17l-1.5 1.5"/></svg>',
 "story":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M12 6.6c-2-1.5-4.4-1.9-7-1.4v12.2c2.6-.5 5-.1 7 1.4 2-1.5 4.4-1.9 7-1.4V5.2c-2.6-.5-5-.1-7 1.4z"/><path d="M12 6.6v12.2"/></svg>',
 "work":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="3.2" y="7.2" width="17.6" height="12.6" rx="2.4"/><path d="M8.8 7.2V5.9a1.7 1.7 0 0 1 1.7-1.7h3a1.7 1.7 0 0 1 1.7 1.7v1.3"/><path d="M3.2 12.4h17.6"/></svg>',
 "doc":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13.8 3.4H7.4A2 2 0 0 0 5.4 5.4v13.2a2 2 0 0 0 2 2h9.2a2 2 0 0 0 2-2V8.2z"/><path d="M13.6 3.4v3.9a1 1 0 0 0 1 1h4"/><path d="M8.8 13h6.4M8.8 16.4h4.2"/></svg>',
 "mail":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"><rect x="2.8" y="5.4" width="18.4" height="13.2" rx="2.4"/><path d="m3.6 7.2 7.3 5.2a2 2 0 0 0 2.2 0l7.3-5.2"/></svg>',
}

NAV = [("Story", "index.html"), ("Work", "work.html"), ("Contact", "contact.html")]

CHEV = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="m{d}"/></svg>')


# ═══════════════════════ shared chrome ═══════════════════════
def head(title, desc, depth=0):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>/* apply the stored appearance before first paint, so there is no flash */
(function(){{try{{var t=localStorage.getItem("theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}}})();</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="author" content="Karthikeya Gadadhasu">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="stylesheet" href="{up}assets/css/style.css?v={ASSET_VERSION}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='22' fill='%230071E3'/><text x='50' y='71' font-size='58' font-family='-apple-system,SF Pro Display,system-ui,sans-serif' font-weight='600' fill='%23fff' text-anchor='middle'>K</text></svg>">
</head>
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
    Figures are approximate and represent brand-level or company-level results delivered by
    cross-functional teams I led or contributed to, not results attributable to me alone.</p>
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
    else:
        def srcset(ext):
            return f'srcset="{base}.{ext}"'
    lazy_attr = ' loading="lazy"' if lazy else ""
    # the JPEG fallback gets the same responsive set, so a browser without
    # AVIF or WebP still downloads the small file on a small screen
    img_ss = (f' srcset="{base}-{small}.jpg {small}w, {base}.jpg {w}w" sizes="{sizes}"'
              if small and sizes else "")
    return ('<picture>'
            f'<source type="image/avif" {srcset("avif")}>'
            f'<source type="image/webp" {srcset("webp")}>'
            f'<img src="{base}.jpg"{img_ss} width="{w}" height="{h}" alt="{html.escape(alt)}"'
            f'{lazy_attr} decoding="async"></picture>')


def plates(items, depth=0):
    out = ['<div class="plates">']
    for stem, w, h, alt, cap in items:
        out.append("<figure>"
                   + pic(stem, w, h, alt, depth=depth, small=500,
                         sizes="(max-width:734px) 92vw, (max-width:980px) 46vw, 300px")
                   + f"<figcaption>{html.escape(cap)}</figcaption></figure>")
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


MODULES_23 = [
 "Catalogue V2", "Design Catalogue", "Collections", "Fabrics", "Masters",
 "Leads CRM", "Customers", "POS", "Marketing", "Franchises",
 "Production", "Sourcing", "Outsource Vendors", "Inventory",
 "Fulfilment", "Returns", "Delayed Reporting",
 "Finance", "GST", "Hiring", "Team Access", "AI Chats", "Style Assist",
]
assert len(MODULES_23) == 23, len(MODULES_23)

SPINE = [
 ("Lead", "Captured once, from any channel, with the source attached."),
 ("Order", "Confirmed intent becomes a record the floor can act on."),
 ("Production", "Shop-floor stages, visible without anyone chasing a status."),
 ("Catalogue", "One truth for SKUs, variants and imagery."),
 ("Customer", "The history that makes the next sale cheaper than the first."),
 ("Fulfilment", "Dispatch closes the loop and writes back to the record."),
]

PLATES = [
 ("oramas-team", 588, 618,
  "Five members of the Oramas team in branded shirts, on site at a brand activation",
  "The team, on site."),
 ("karthikeya-speaking", 760, 1140,
  "Karthikeya standing to speak into a microphone at a BNI Hitech chapter meeting",
  "Speaking at BNI Hitech."),
 ("karthikeya-award", 596, 856,
  "Karthikeya receiving an award on stage alongside two other people",
  "Picking up an award."),
]


SKILLS = [
 ("Product and systems",
  "Internal platforms and tools, workflow and systems design, product strategy, "
  "roadmapping, PRDs and delivery, e-commerce (Shopify), AI-assisted products"),
 ("Strategy and business",
  "Business strategy, growth strategy, go-to-market, pricing and positioning, "
  "business development, strategic planning"),
 ("Growth and marketing",
  "Performance marketing, Meta Ads, conversion, campaign and sale calendars, "
  "content and social strategy, lead generation and lead quality"),
 ("Operations and team",
  "Team building and management, cross-functional leadership, stakeholder "
  "management, hiring, process and SOP design, client and account management"),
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



def build_photo_notes():
    """Two distinct moments, using responsive versions of the original photos."""
    return f"""<div class="journey-moments" id="people-and-moments" aria-labelledby="moments-title">
  <div class="moments-intro"><p class="eyebrow">Beyond the screen</p>
    <h3 id="moments-title">The people side<br>of the journey.</h3>
    <p>A few moments from the conversations and events along the way.</p></div>
  <div class="moments-photos">
    <figure class="moment-photo moment-photo--speaking">
      <a href="assets/img/karthikeya-speaking.jpg" target="_blank" rel="noopener" aria-label="Open the full speaking photo in a new tab">
        {pic("karthikeya-speaking",760,1140,"Karthikeya speaking into a microphone at a BNI Hitech gathering",small=500,sizes="(max-width:734px) 44vw, 260px")}
      </a>
      <figcaption><span>In conversation</span><p>Speaking at a BNI Hitech gathering.</p><a href="assets/img/karthikeya-speaking.jpg" target="_blank" rel="noopener">View full photo <span aria-hidden="true">↗</span></a></figcaption>
    </figure>
    <figure class="moment-photo moment-photo--award">
      <a href="assets/img/karthikeya-award.jpg" target="_blank" rel="noopener" aria-label="Open the full award presentation photo in a new tab">
        {pic("karthikeya-award",596,856,"Karthikeya standing on the right with two people at an award presentation",small=500,sizes="(max-width:734px) 44vw, 260px")}
      </a>
      <figcaption><span>A moment on stage</span><p>At an award presentation.</p><a href="assets/img/karthikeya-award.jpg" target="_blank" rel="noopener">View full photo <span aria-hidden="true">↗</span></a></figcaption>
    </figure>
  </div>
</div>"""


def build_agency_story():
    stages = [
        ("Win the work", "Business development", "From a conversation to a clear scope.",
         "I worked across pitches, scopes and client relationships, and stayed involved as the work moved into delivery.",
         ["Understand the brief", "Shape the scope", "Carry it into delivery"],
         ["Pitch", "Scope", "Client"], "100+", "Pitches made"),
        ("Organize delivery", "Delivery systems", "Make the work repeatable.",
         "When delivery depended on people remembering everything, I built SOPs, tracking and client reporting to give the team a shared way to work.",
         ["Write down the process", "Track the work", "Report back to clients"],
         ["SOPs", "Tracking", "Reporting"], "20+", "Accounts managed"),
        ("Build the team", "Hiring and operations", "Build capacity around the systems.",
         "I helped hire against the systems we had built, rather than only against the backlog. The team grew to 25+ people, including freelancers.",
         ["Identify the capacity needed", "Hire around the work", "Hand over with a process"],
         ["Hiring", "Systems", "Handover"], "25+", "People, including freelancers"),
    ]
    out = [f"""<section class="section oramas-build agency-story" id="oramas" aria-labelledby="oramas-title">
<div class="wrap--wide">
  <div class="section-top"><div><p class="section-label">03 / Building Oramas</p>
  <h2 class="headline-sm" id="oramas-title">First, win the work.<br>Then, build what holds it together.</h2></div>
  <a class="link" href="work/oramas.html">The full story <span aria-hidden="true">↗</span></a></div>
  <div class="agency-intro"><div><p class="eyebrow">From the first employee onward</p>
  <p>We started with the founders, me, and no delivery layer. My role grew across business development, delivery systems and hiring as Oramas became a tech and marketing agency.</p>
  <p class="agency-instruction">Explore the three parts of that work below.</p></div>
  <figure>{pic("oramas-team",588,618,"The Oramas team on site at a brand activation",small=500,sizes="(max-width:734px) 90vw, 320px")}<figcaption>The team, on site.</figcaption></figure></div>
  <div class="agency-explorer" data-brand-explorer>
  <div class="agency-stages" data-brand-options hidden aria-label="Explore how Oramas developed">"""]
    for i, (title, *_rest) in enumerate(stages):
        out.append(f'<button type="button" class="agency-stage" data-brand-target="agency-stage-{i}" aria-controls="agency-stage-{i}" aria-pressed="{str(i==0).lower()}"><span>0{i+1}</span><b>{title}</b><span aria-hidden="true">↗</span></button>')
    out.append('</div><div class="agency-panels">')
    for i, (title, category, heading, body, actions, nodes, metric, label) in enumerate(stages):
        out.append(f'<article class="agency-panel" id="agency-stage-{i}" data-brand-panel aria-labelledby="agency-title-{i}"><div class="agency-diagram"><p class="eyebrow">{category}</p><ol class="agency-nodes">')
        for j,node in enumerate(nodes):
            out.append(f'<li><span class="node-index">0{j+1}</span><strong>{node}</strong></li>')
        out.append(f'</ol><div class="agency-proof"><b>{metric}</b><span>{label}</span></div></div><div class="agency-detail"><p class="eyebrow">What I worked on / 0{i+1}</p><h3 id="agency-title-{i}">{heading}</h3><p>{body}</p><ul>')
        out.extend(f'<li>{action}</li>' for action in actions)
        out.append('</ul></div></article>')
    out.append('</div></div><div class="agency-outcomes"><p>Where the company grew to</p>'+highlights([("25+","Person team"),("₹10L+","Monthly recurring revenue"),("100+","Pitches made"),("20+","Accounts managed")])+'</div><p class="agency-note">Company-level figures; delivered with the founders and team. The stages describe my work, rather than attributing these results to one activity.</p></div></section>')
    return "\n".join(out)


def build_contribution_directory():
    names = ["Hilo Design", "Oramas", "Smile Guard", "Nilah Collective", *BRANDS]
    cases = {case["name"]:(slug,case) for slug,case in CASES.items()}
    out = ["""<section class="section home-brands contribution-section" id="brands" aria-labelledby="brands-title"><div class="wrap--wide">
<div class="section-top"><div><p class="section-label">04 / The work behind the logos</p><h2 class="headline-sm" id="brands-title">A brand is the starting point.<br>Here’s where I came in.</h2></div><p class="body dim measure">Choose a brand to explore my contribution, then visit its website or Instagram.</p></div>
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
            out.append('<p class="contribution-summary">Performance marketing focused on clinic lead generation.</p><ul class="contribution-work"><li><h4>Lead quality</h4><p>Worked on generating clinic appointments, with the emphasis on real appointments rather than cheap clicks.</p></li></ul><a class="link" href="work.html#'+brand_id(name)+'">Explore my wider growth work <span aria-hidden="true">↗</span></a>')
        else:
            out.append(f'<p class="contribution-summary">Part of the brand portfolio I worked with through Oramas.</p><div class="contribution-invite"><h4>Let’s talk about this work.</h4><p>Get in touch for a walkthrough of my contribution to {html.escape(name)}.</p><a class="link" href="mailto:{MAIL}?subject=Work%20at%20{html.escape(name.replace(" ","%20"),quote=True)}">Ask me about this project <span aria-hidden="true">↗</span></a></div>')
        links=brand_links(name)
        if links:
            out.append('<div class="contribution-destinations"><p class="eyebrow">Explore the brand</p>'+links+'</div>')
        out.append('<a class="directory-return" href="#brand-directory">← Choose another brand</a></article>')
    out.append('</div></div></div></section>')
    return "\n".join(out)


# ═══════════════════════════ HOME ════════════════════════════
def build_home():
    p = [head("Karthikeya Gadadhasu — product and growth",
              "Business understanding, product delivery, growth and operations. My journey "
              "from Hilo Design to helping build Oramas, and the brands I worked with.")]
    p.append(nav(current="index.html"))
    p.append('<main id="main" class="home-page flow-home">')

    # 1. Hero — the existing editorial design stays intact.
    p.append(f"""<section class="hero home-hero wrap--wide">
  <div class="hero-copy">
    <p class="eyebrow">Product · Growth · Operations</p>
    <h1 class="headline-xl">I take the part of a business <em>nobody owns yet.</em></h1>
    <p class="intro dim measure-lg">Product and growth. In two years: the operating system a
      menswear brand runs on, the ad account that fills it, and the people who work it.</p>
    <div class="actions">
      <a class="btn" href="work.html">See the work <span aria-hidden="true">↗</span></a>
      <a class="link" href="contact.html">Get in touch</a>
    </div>
  </div>
  <div class="hero-visual">
    <figure class="portrait-frame">
      {pic("karthikeya-portrait", 860, 1075, "Karthikeya Gadadhasu",
           small=560, sizes="(max-width:734px) 88vw, 42vw", lazy=False)}
      <figcaption>Karthikeya Gadadhasu <span>Hyderabad, India</span></figcaption>
    </figure>
    <span class="portrait-note" aria-hidden="true">Business ×<br>product × growth</span>
  </div>
  <div class="hero-bottom">
    <p class="availability"><span aria-hidden="true"></span>Open to work · Hyderabad or remote</p>
    <p class="hero-disciplines">Business understanding. Product delivery. People.</p>
  </div>
</section>""")

    # 2. A compact introduction to the four parts of the work.
    strength_icons = [
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10m8 10V4m8 16v-7M2 20h20"/><path d="m3 7 6-4 6 6 6-4"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><path d="M14 6h4v4M6 14v4h4M10 6h4m4 4v4M6 10v4m4 4h4"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17 9 11l4 4 8-10M15 5h6v6"/><path d="M3 21h18"/></svg>',
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2M16 5a3 3 0 0 1 0 6m3 9v-2a6 6 0 0 0-2-4.5"/></svg>',
    ]
    strengths = [
        ("Business understanding", "Find the problem, understand the business impact, and turn it into a plan.", "100+ pitches made"),
        ("Product delivery", "Work from flows and PRDs through design, development, testing and user feedback.", "23 modules shipped"),
        ("Growth in practice", "Connect campaigns, lead quality, storefronts and the teams that turn interest into business.", "₹97L+ media managed"),
        ("Teams and operations", "Build the hiring, SOPs and delivery systems that help a growing team work together.", "25+ person team"),
    ]
    p.append('<section class="section home-strengths" id="strengths" aria-labelledby="strengths-title">'
             '<div class="wrap--wide"><div class="section-top"><div>'
             '<p class="section-label">01 / What I bring</p>'
             '<h2 class="headline-sm" id="strengths-title">One person. A few connected strengths.</h2>'
             '</div></div><div class="strength-grid">')
    for icon, (title, body, metric) in zip(strength_icons, strengths):
        p.append(f'<article class="strength-item"><span class="strength-icon" aria-hidden="true">{icon}</span>'
                 f'<h3>{html.escape(title)}</h3><p>{html.escape(body)}</p>'
                 f'<span class="strength-metric">{html.escape(metric)}</span></article>')
    p.append('</div></div></section>')

    # 3. Scroll-enhanced journey; every milestone remains readable without JS.
    p.append(f"""<section class="section home-journey flow-journey" id="journey" aria-labelledby="journey-title">
  <div class="wrap--wide">
    <div class="section-top"><div>
      <p class="section-label">02 / My journey</p>
      <h2 class="headline-sm" id="journey-title">A degree. A real business.<br>Then a business to help build.</h2>
    </div><p class="body dim measure">Each step gave me a different part of the same problem: how to turn an idea into something that works.</p></div>
    <div class="journey-track" data-journey>
      <div class="journey-line" aria-hidden="true"><span class="journey-progress" data-journey-progress></span></div>
      <article class="journey-step" data-journey-step>
        <span class="journey-marker" aria-hidden="true">01</span>
        <p class="journey-date">2021 — 2024 / College</p>
        <div class="journey-body"><h3>Learning to bring people around an idea.</h3>
          <p>Computer science at Marri Laxman Reddy Institute of Technology, Hyderabad. I founded the E-Cell and served as Vice President, working on events, teams and sponsors. Best Entrepreneurship Idea, 2024.</p>
        </div>
      </article>
      <article class="journey-step" data-journey-step>
        <span class="journey-marker" aria-hidden="true">02</span>
        <p class="journey-date">July 2024 / Hilo Design</p>
        <div class="journey-body"><h3>Understanding the business from the floor up.</h3>
          <p>I joined Hilo Design as a product intern, straight out of college. The first three months were order management and fulfilment for a make-to-order menswear brand running on WhatsApp, paper and memory.</p>
          <p>That became product work: mapping flows, writing PRDs, working with designers and developers, testing, rolling out and learning from users.</p>
        </div>
      </article>
      <article class="journey-step journey-step--oramas" data-journey-step>
        <span class="journey-marker" aria-hidden="true">03</span>
        <p class="journey-date">Late 2024 / Oramas</p>
        <div class="journey-body"><h3>A founder started an agency.<br>I became its first employee.</h3>
          <p>One of Hilo Design’s founders started Oramas about three months after I joined. I took responsibility across both businesses, helping build the agency while continuing the Hilo work.</p>
          <a class="link" href="#oramas">Here’s what came next <span aria-hidden="true">↓</span></a>
        </div>
      </article>
    </div>
    {build_photo_notes()}
  </div>
</section>""")

    p.append(build_agency_story())
    p.append(build_contribution_directory())

    # 6. An explicit end to the story, with real contact details.
    p.append(f"""<section class="section home-contact flow-contact" id="contact" aria-labelledby="home-contact-title">
  <div class="wrap--wide">
    <div class="contact-copy">
      <p class="section-label">05 / What’s next</p>
      <h2 class="headline" id="home-contact-title">Let’s build the<br>next chapter.</h2>
      <p class="intro dim measure">I’m looking for a full-time role in Founder’s Office, Chief of Staff or Growth. Based in Hyderabad, open to remote work.</p>
      <div class="actions"><a class="btn" href="mailto:{MAIL}">Let’s talk <span aria-hidden="true">↗</span></a><a class="link" href="resume.html">View my résumé</a></div>
    </div>
    <div class="contact-details">
      <a class="contact-detail" href="mailto:{MAIL}"><span class="contact-detail-label">Email</span><span>{MAIL}</span><span class="contact-detail-arrow" aria-hidden="true">↗</span></a>
      <a class="contact-detail" href="tel:{PHONE_HREF}"><span class="contact-detail-label">Phone</span><span>{PHONE}</span><span class="contact-detail-arrow" aria-hidden="true">↗</span></a>
      <a class="contact-detail" href="{LINKEDIN}" rel="noopener"><span class="contact-detail-label">LinkedIn</span><span>Karthikeya Gadadhasu</span><span class="contact-detail-arrow" aria-hidden="true">↗</span></a>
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
       tile="The company I helped build. I was the first employee; it's a 25+ person team now.",
       line="I was the first employee. Two years later it's a 25+ person team, and I built the "
            "business development, the delivery systems and the hiring that got it there.",
       out=[("25+", "Person team"), ("₹10L+", "MRR, from zero"),
            ("100+", "Pitches made"), ("20+", "Accounts managed")]),
  dict(slug="hilo-design", name="Hilo Design", mark="HD", tint="#C9852F",
       sector="Premium menswear, made to order", when="July 2024 — Present",
       href="work/hilo-design.html",
       tile="A brand where production is the whole business. I built the system it runs on, "
            "then ran the ad account and the sale calendar on top of it.",
       line="Everything ships made to order, so production is the whole business. I built the "
            "system it runs on, then ran the ad account and the sale calendar on top of it.",
       out=[("23", "Modules shipped"), ("₹97L+", "Media managed"),
            ("~₹7 Cr", "Revenue, two years"), ("12–13", "Sale campaigns run")]),
  dict(slug="smile-guard", name="Smile Guard", mark="SG", tint="#2BA89A",
       sector="AI dental platform", when="Nov 2025 — Mar 2026",
       href="work/smile-guard.html",
       tile="An AI platform that reads a scan of your teeth and puts a doctor on the other "
            "end of it. Three surfaces, one patient.",
       line="An AI platform that reads a scan of your teeth, tells you what's wrong, and puts "
            "a doctor on the other end of it. Three surfaces, one patient, one small team.",
       out=[("3", "Surfaces scoped"), ("1", "Pricing model rebuilt"),
            ("E2E", "Patient journey mapped")]),
  dict(slug="nilah-collective", name="Nilah Collective", mark="NC", tint="#8E6BD0",
       sector="Custom gifting, business to business", when="2024 — 2025",
       href="work/nilah-collective.html",
       tile="A gifting brand that looks direct-to-consumer and earns business-to-business, on "
            "a budget with no room to miss.",
       line="It looks direct-to-consumer and earns business-to-business. The job was finding "
            "the buyer who places one order worth a hundred of the others.",
       out=[("₹3L", "Ad budget"), ("₹1 Cr+", "Revenue generated"),
            ("B2B", "Where the volume sat")]),
  dict(slug=None, name=f"{len(BRANDS)} more brands", mark=f"+{len(BRANDS)}", tint=None,
       sector="Across the book", when="2024 — 2026", href=None, tile="",
       line="The rest of the portfolio I ran through Oramas, across healthcare, beauty, "
            "jewellery, food, events and retail.",
       out=[(str(len(BRANDS)), "Additional brands"), ("100+", "Pitched in total"),
            ("20+", "Accounts managed")],
       jobs=[("Growth strategy",
              "Where each brand should compete, what it should be known for, and which lever "
              "deserved the budget first."),
             ("Performance marketing",
              "In the ad accounts. Clinic lead generation for Zoh Aesthetics was the clearest "
              "win — real appointments, not just cheap clicks."),
             ("E-commerce",
              "Storefronts and the path from first click to a completed order."),
             ("Content strategy",
              "What got made, for whom, and on what cadence."),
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
 ("account-management", "Account Management", "Owning client context, scope, timelines and the ongoing relationship.", [("oramas",[1])]),
 ("delivery-systems", "Delivery Systems & Operations", "Processes, tracking and internal systems that make work repeatable.", [("oramas",[5]),("hilo-design",[0,2])]),
 ("marketing", "Marketing & Content", "Content production, campaign planning and the work that brings a brand to market.", [("oramas",[3]),("hilo-design",[5]),("smile-guard",[5])]),
 ("ecommerce", "E-commerce & Websites", "Storefronts and the journey from an enquiry to a purchase or qualified brief.", [("hilo-design",[3]),("nilah-collective",[0])]),
 ("user-experience", "User Experience & Adoption", "Making software work for the people who need to use it.", [("hilo-design",[1]),("smile-guard",[4])]),
 ("pricing", "Pricing & Commercial Strategy", "Connecting product plans and positioning to how customers buy.", [("smile-guard",[3]),("nilah-collective",[1])]),
]


WORK_GROUPS = [
 ("product-projects", "Product & Projects", "From understanding the business to coordinating the product and making it usable.", ["product-management", "project-management", "ecommerce", "user-experience"], ["Product management", "Project management", "User experience & adoption", "Websites & e-commerce"]),
 ("growth-marketing", "Growth & Marketing", "Campaigns, content and creative work connected to acquisition and growth.", ["performance-marketing", "marketing", "creative-direction"], ["Performance marketing", "Content", "Campaigns", "Creative direction"]),
 ("business-clients", "Business & Clients", "Winning work and owning the relationship as it moves into delivery.", ["business-development", "account-management"], ["Business development", "Account management"]),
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
              "The company I helped build and the client programmes I ran through it: "
              "Oramas, Hilo Design, Smile Guard and Nilah Collective.")]
    p.append(nav(current="work.html"))
    p.append('<main id="main" class="work-page">')
    p.append('<noscript><style>.work-page .entry{display:block!important}.work-page .entry+.entry{margin-top:64px}</style></noscript>')
    p.append("""<section class="hero wrap center" style="padding-bottom:0">
  <h1 class="headline-xl">Explore my work.</h1>
  <p class="intro dim measure" style="margin-top:20px">Start with a company, or explore what I handled across product, growth, marketing and operations.</p>
  <p class="work-view-note">Oramas is the agency I helped build. The other companies are client work.</p>
</section>""")

    p.append('<div class="work-view-switch" role="group" aria-label="Browse work by" hidden><button type="button" data-work-mode="company" aria-controls="work-company-view" aria-pressed="true">By company</button><button type="button" data-work-mode="roles" aria-controls="work-role-view" aria-pressed="false">By responsibility</button></div>')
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
  <div class="center">
    <p class="eyebrow">{html.escape(e['sector'])}</p>
    <h2 class="headline-sm">{html.escape(e['name'])}</h2>
    <p class="body-lg dim measure" style="margin-top:14px">{html.escape(e['line'])}</p>
    <p class="caption" style="margin-top:12px">{html.escape(e['when'])}</p>
  </div>
  <div style="margin-top:clamp(38px,5vw,56px)">{highlights(e['out'])}</div>
  <div class="jobs center" style="margin-top:clamp(38px,5vw,56px)">
    <p class="caption" style="margin-bottom:14px">What I did there</p>
    {"".join(radios)}
    <div class="jobchips">{"".join(chipels)}</div>
    <div class="jobdetails">{"".join(details)}</div>
  </div>
  <div class="actions center" style="margin-top:clamp(26px,3.4vw,38px)">{go}</div>
{brand_links(e["name"])}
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
              "work and consulting engagements.")]
    p.append(nav(current="contact.html"))
    p.append('<main id="main" class="contact-page">')
    p.append(f"""<section class="hero wrap center">
  <h1 class="headline-xl">Need someone to hold the thing that has no owner?</h1>
  <p class="intro dim measure" style="margin-top:20px">Open to full-time work, and to
    consulting where strategy needs to become something that actually ships.</p>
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
      <h3>What I owned, and where</h3>
      <p>Five programmes, and the disciplines I held on each one.</p>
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
          "100+ pitches across D2C, healthcare, beauty, jewellery, events and retail — and I "
          "carried the ones that converted through into delivery rather than handing them over."),
         ("Account management",
          "Key account manager on the brands I brought in: scope, timelines, cross-team "
          "coordination and the client relationship."),
         ("Performance marketing",
          "In the ad accounts running acquisition and lead generation, not briefing someone else to."),
         ("Content and production",
          "Strategy, shoots and the creative pipeline in the early days, before there was a "
          "team to hand them to."),
         ("Hiring",
          "Grew the team from the founding stage to 25+, including the photographers, models "
          "and freelancers around the core."),
         ("Delivery systems",
          "SOPs, tracking and client reporting, none of which existed before someone sat "
          "down and built them.")],
  showsystem=False,
  call=[("Situation", "Real demand and no delivery layer. Everything that worked, worked "
         "because a specific person remembered to do it."),
        ("Options", "Keep selling and hire ahead of the mess, or slow the intake down and "
         "build the systems first."),
        ("The call", "Both, in the same quarter. Sell, then write the SOP for whatever was "
         "just sold, so the second time it ran without me."),
        ("Why it held", "Business development and delivery were never separate departments. "
         "The person making the promise was the person who'd have to keep it.")],
  pull="Business development was never a separate department.",
  extra=("How it grew", "Three phases, each one forced by the last.",
         [("Do everything", "Content, shoots, ad accounts, decks and delivery, because there "
           "was nobody else to do them."),
          ("Write it down", "SOPs, tracking and client reporting, so the work stopped "
           "depending on who happened to remember it."),
          ("Hand it over", "Hiring against the systems rather than against the backlog, up "
           "to 25+ people including freelancers.")]),
  out=[("25+", "People, from the founding stage"), ("20+", "Brands managed"),
       ("100+", "Pitches made"), ("₹10L+", "Monthly recurring revenue")],
  nxt=("hilo-design.html", "Hilo Design — the operating system, and the growth on top of it")),

"hilo-design": dict(
  title="Hilo Design — case study",
  desc="Product, platform, performance and growth for a premium make-to-order menswear brand: "
       "23 modules shipped, ₹97L+ of media managed and roughly ₹7 Cr of revenue across two years.",
  name="Hilo Design",
  kicker="Premium menswear, made to order",
  lede="A premium menswear brand that makes everything to order, which means production is "
       "the whole business. I arrived as the product intern who mapped it and ended up owning "
       "the system, the ad account and the sale calendar.",
  meta=[("Role", "Product and growth, via Oramas"), ("Timeline", "July 2024 — Present"),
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
          "management, plus the company's own task, SOP and approvals layer. I wrote the PRDs "
          "and sat between the founder, the designer, the developer and the floor."),
         ("Adoption",
          "The hardest part by a distance. Most of the people who had to use it had never "
          "worked inside software, so every screen was built for someone with no software "
          "background, and I rolled it out in person until it was the default."),
         ("An internal CRM",
          "So lead and customer data stopped living in spreadsheets and in people's heads."),
         ("The storefront",
          "Shopify, end to end — conversion, content, design and development. Rebuilt more "
          "than ten times across two years as the brand's positioning moved."),
         ("Performance marketing",
          "₹97L+ of media managed, in the account rather than over it, working daily with the "
          "tele-calling and stylist teams on appointment bookings and lead quality."),
         ("The sale calendar",
          "Six campaigns a year, twelve to thirteen so far. For Wedding Mela we put five "
          "grooms on the street in full kit and let the city film them — 10M+ organic views "
          "for the cost of the clothes. Then the Summer Sale, Fit Check Bro for Rakhi, "
          "Diwali and Dasara."),
         ("Hiring the tele-calling team",
          "Interviewed 100+ people, hired three to four, and built the quality process they "
          "worked to."),
         ("Creative direction",
          "Three catalogue photoshoots with large production houses."),
         ("What's next",
          "An AI stylist app that reads measurements and body type to recommend product — "
          "product and design mine, development with a partner agency, launching shortly — "
          "and an unlimited-catalogue system for generating and testing ranges in public.")],
  showsystem=True,
  call=[("Situation", "Orders were re-entered at three points, status lived in people's "
         "heads, and the staff who would have to adopt any system had never worked inside "
         "software."),
        ("Options", "Buy an off-the-shelf ERP and fight the adoption battle, or design a "
         "lighter system shaped around how the floor already worked."),
        ("The call", "Build the spine ourselves, design every screen for someone with no "
         "software background, then roll it out in person until it became the default."),
        ("Why it held", "It removed a step instead of adding one. Adoption came from the "
         "system being faster than the workaround it replaced, not from anyone being told "
         "to use it.")],
  pull="A system nobody opens is a system that doesn't exist.",
  extra=("Performance marketing, three attempts",
         "The channel didn't work until the third structure. Each failure said what to try next.",
         [("Sell from the ad", "Ran straight for sales. Premium make-to-order has too long a "
           "consideration window to close in one click."),
          ("Collect leads", "Moved to lead generation. Volume arrived and quality didn't, "
           "until the tele-calling team and the quality process existed to work it."),
          ("Forms, on our own ground", "Website forms tied to the stylist and appointment "
           "flow, so the ad bought an appointment rather than a click.")]),
  out=[("23", "Modules shipped"), ("₹97L+", "Media managed"),
       ("~₹7 Cr", "Revenue across two years"), ("12–13", "Sale campaigns run"),
       ("10M+", "Organic views, Wedding Mela"), ("100+", "Interviewed to hire the tele team")],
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
           "The founding team had the clinical thinking. What they needed was someone to hold "
           "the product and commercial structure steady while they built, and to run the "
           "marketing that would meet it."],
  owned=[("Product, across three surfaces",
          "The consumer mobile app, the user panel and the admin panel — requirements, flows, "
          "and the order they would be built in."),
         ("Ideation and design direction",
          "Worked the concept through with the founders and the design team, and stayed with "
          "it into development."),
         ("Positioning",
          "Reframed what the product is for and which audience it leads with, so the story "
          "stopped competing with itself."),
         ("Subscription and pricing",
          "Repackaged the plan around how the platform actually gets used rather than how it "
          "was first imagined."),
         ("The patient journey",
          "Mapped end to end, from the AI oral scan through to the handoff to a doctor."),
         ("Marketing",
          "Content production through Oramas, plus performance marketing: several strategies "
          "tested against real numbers rather than one plan defended.")],
  showsystem=False,
  call=[("Situation", "Three surfaces, one small team, and pressure to show progress on all "
         "three fronts at once."),
        ("Options", "Build thin versions of all three in parallel to keep every stakeholder "
         "visible, or sequence them and accept that two audiences wait."),
        ("The call", "Sequence against the patient journey. Consumer first, because the scan "
         "creates the relationship and the data the other two need; doctor second, where the "
         "clinical value lands; admin last, to scale what's proven."),
        ("Why it held", "The order was argued from the patient's path rather than the org "
         "chart, so nobody could read it as their team being deprioritised.")],
  pull="Three seats on one patient journey, not three parallel roadmaps.",
  extra=("The sequence",
         "Consumer, doctor and admin aren't three roadmaps. They're one patient journey seen "
         "from three seats.",
         [("Consumer", "The scan, and the entry point. Establishes the patient relationship "
           "and the data everything else depends on."),
          ("Doctor", "Only worth building once patients are arriving. Where clinical value "
           "and retention are created."),
          ("Admin", "The control layer. Scales what the first two prove.")]),
  out=[("3", "Surfaces scoped and sequenced"), ("1", "Pricing model rebuilt"),
       ("E2E", "Patient journey mapped, scan to doctor")],
  nxt=("nilah-collective.html", "Nilah Collective — ₹3L of spend into ₹1 Cr+ of B2B gifting")),

"nilah-collective": dict(
  title="Nilah Collective — case study",
  desc="Storefront, growth strategy and performance marketing for a custom business-to-business "
       "gifting brand: ₹3L of ad spend into ₹1 Cr+ of revenue.",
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
          "Where the brand should compete, what it should be known for, and which levers "
          "deserved budget first. Developed start to finish."),
         ("Performance marketing",
          "In the account, targeting the corporate buyer rather than the gift-shopper, "
          "against a deliberately small budget.")],
  showsystem=False,
  call=[("Situation", "A small budget, and a product whose real customer places one order "
         "worth a hundred retail ones."),
        ("Options", "Run consumer gifting campaigns and take the volume that comes, or spend "
         "narrowly against the corporate buyer and accept far fewer conversions."),
        ("The call", "Optimise for the enquiry, not the sale. Fewer and more expensive leads, "
         "qualified on the brief rather than on the click."),
        ("Why it held", "At a ₹3L budget there was no room to buy reach. The only way the "
         "arithmetic worked was if a single converted enquiry paid for the whole quarter.")],
  pull="A cheap conversion that finds the wrong buyer is just an efficient way to spend the budget.",
  extra=None,
  out=[("₹3L", "Ad budget"), ("₹1 Cr+", "Revenue generated"),
       ("B2B", "Where the volume actually sat")],
  nxt=("oramas.html", "Oramas — first employee to a 25+ person team")),
}


def build_case(slug, c):
    p = [head(c["title"] + " — Karthikeya Gadadhasu", c["desc"], depth=1)]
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
             '<h2 class="headline-sm">What I owned</h2>'
             f'<div style="margin-top:clamp(24px,3vw,34px)">{plain_list(c["owned"])}</div>'
             "</div></section>")

    if c["showsystem"]:
        p.append(f"""<section class="section"><div class="wrap">
  <h2 class="headline-sm">The system</h2>
  <p class="body-lg dim measure-lg" style="margin-top:18px">The business ran on messages, paper
    and memory. The same order was re-entered at three different points.</p>
  <div style="margin-top:clamp(28px,3.6vw,40px)">{shot(depth=1)}</div>
  <div style="margin-top:clamp(30px,4vw,44px)">{modules(MODULES_23)}</div>
  <div style="margin-top:clamp(34px,4.5vw,52px)">
    <h3 class="title">Lead to fulfilment, one continuous spine</h3>
    <div style="margin-top:20px">{steps(SPINE)}</div>
  </div>
</div></section>""")

    p.append('<section class="section section--alt"><div class="wrap">'
             '<h2 class="headline-sm">The call I made</h2>'
             f'<div style="margin-top:clamp(24px,3vw,34px)">{plain_list(c["call"])}</div>'
             f'<p class="pull" style="margin-top:clamp(40px,5vw,60px)">{html.escape(c["pull"])}</p>'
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
              "Hyderabad, India.")]
    p.append(nav(current=None, resume_label="Save as PDF", resume_print=True))
    p.append('<main id="main" class="resume-page"><div class="section wrap"><div class="cv">')
    p.append(f"""<header style="padding-bottom:clamp(26px,3.4vw,38px)">
  <h1 class="headline">Karthikeya Gadadhasu</h1>
  <p class="intro dim" style="margin-top:12px">Product and systems, growth, operations.</p>
  <div class="cv__head">
    <span>Hyderabad, India</span>
    <a href="tel:{PHONE_HREF}">{PHONE}</a>
    <a href="mailto:{MAIL}">{MAIL}</a>
    <a href="{LINKEDIN}" rel="noopener">linkedin.com/in/karthikeya-gadadhasu</a>
  </div>
</header>""")

    p.append("""<section><h2>Profile</h2>
<p class="body dim">Two years building product and growth from the founding stage. Joined Hilo
Design as a product intern in July 2024 and specified and shipped the 23-module platform the
brand now runs on; became the first employee of Oramas three months later and helped grow it to
a 25+ person team at ₹10L+ monthly recurring revenue. Hands-on across product, internal
platforms, e-commerce, performance marketing, business development, hiring and operations, over
20+ client brands in fashion, D2C, healthcare, beauty and retail.</p></section>""")

    p.append('<section><h2>Core competencies</h2><div class="skills">' + "".join(
        f"<div><h3>{html.escape(k)}</h3><p>{html.escape(v)}</p></div>" for k, v in SKILLS)
        + "</div></section>")

    p.append("""<section><h2>Experience</h2>
<div class="era">
  <div class="era__when">2024 — Present</div>
  <div>
    <h3>Business development, product and operations</h3>
    <p class="era__org">Oramas — content, performance and tech agency, Hyderabad</p>
    <ul>
      <li>Joined as the first employee and played a central role in building and scaling the company, growing the team from founding stage to 25+ including photographers, models and freelancers.</li>
      <li>Worked directly with the founders across business development, marketing, product, technology and day-to-day operations.</li>
      <li>Made 100+ pitches during the early-stage push and went on to manage 20+ client accounts across fashion, D2C, healthcare, beauty, jewellery, events and retail.</li>
      <li>Acted as key account and project manager on each brand: scope, timelines, cross-team coordination and the client relationship.</li>
      <li>Ran performance marketing in the ad accounts directly, alongside content strategy and production in the early days.</li>
      <li>Helped scale the business to ₹10L+ monthly recurring revenue, and built the SOPs, tracking and client-reporting infrastructure from scratch.</li>
    </ul>
  </div>
</div>
<div class="era">
  <div class="era__when">July 2024 — Present</div>
  <div>
    <h3>Product manager</h3>
    <p class="era__org">Hilo Design — premium make-to-order menswear, Hyderabad</p>
    <ul>
      <li>Joined as a product intern straight out of college; first three months spent building order management and fulfilment for a business running on WhatsApp, paper and memory.</li>
      <li>Scoped, specified and shipped a 23-module internal platform spanning lead, order, production, catalogue, customer and fulfilment management, plus task, SOP and approvals.</li>
      <li>Wrote the PRDs and coordinated between the founder, designer, developer and shop floor; drove in-person rollout to staff with no prior software experience.</li>
      <li>Built an internal CRM so lead and customer data stopped living in spreadsheets.</li>
    </ul>
  </div>
</div></section>""")

    clients = [
      ("Hilo Design — premium menswear, made to order", "July 2024 — Present",
       ["Scoped and shipped the brand's internal operating platform: 23 modules across the full lead-to-fulfilment spine.",
        "Owned the Shopify storefront end to end — conversion, content, design and development — rebuilt more than ten times across two years.",
        "Managed ₹97L+ of media; contributed to roughly ₹7 Cr of revenue across two financial years (~₹3 Cr FY2024, ~₹4 Cr FY2025).",
        "Planned and ran six sale campaigns a year, twelve to thirteen to date, including Wedding Mela, the Summer Sale, Fit Check Bro for Rakhi, Diwali and Dasara.",
        "Wedding Mela put five grooms on the street in full kit and generated 10M+ organic views.",
        "Interviewed 100+ candidates to hire and train the tele-calling team, and built the lead-quality process they worked to.",
        "Led 3 catalogue photoshoots with large production houses.",
        "Owns product and design for an AI stylist app recommending by measurement and body type, and an unlimited-catalogue system, both in development."]),
      ("Smile Guard — AI dental platform", "Nov 2025 — Mar 2026",
       ["Product management across three surfaces — consumer mobile app, user panel and admin panel — including requirements, flows and build order.",
        "Redefined platform positioning and rebuilt the subscription and pricing model.",
        "Mapped the patient journey end to end, from AI oral scan through to doctor handoff.",
        "Ran content production and performance marketing for the brand through Oramas."]),
      ("Nilah Collective — custom business-to-business gifting", "2024 — 2025",
       ["Built the Shopify storefront end to end and developed the growth strategy from scratch.",
        "Ran performance marketing targeting corporate buyers rather than retail gift-shoppers.",
        "Generated ₹1 Cr+ in revenue from roughly ₹3L of ad budget, driven by B2B and bulk orders."]),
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
<li>Specified and shipped a 23-module internal platform that a premium make-to-order menswear brand now runs on.</li>
<li>Helped scale Oramas from its first employee to a 25+ member team generating ₹10L+ MRR.</li>
<li>Managed ₹97L+ of media and contributed to roughly ₹7 Cr of Hilo Design revenue across FY2024–FY2025.</li>
<li>Generated ₹1 Cr+ of B2B revenue for Nilah Collective from roughly ₹3L of ad budget.</li>
<li>Ran a campaign that generated 10M+ organic views by putting five grooms on the street.</li>
<li>Founded and led the Entrepreneurship Cell at college; won Best Entrepreneurship Idea, 2024.</li>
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

    for name, size in written:
        print(f"  {name:34} {size / 1024:6.1f} KB")
    print(f"\n{len(written)} pages built")


if __name__ == "__main__":
    main()
