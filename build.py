#!/usr/bin/env python3
"""Builds the La Bottega di Vita website into docs/.  Run:  python3 build.py
Edit works.json for paintings, and the SETTINGS block below for contacts."""
import json, html, shutil, os
from pathlib import Path
from PIL import Image

# ===== SETTINGS =====
SITE = "https://labottegadivita.com"
PHONE = "+371 29225411"
INSTAGRAM = "labottegadivita"
EMAIL = "hello@labottegadivita.com"
MAESTRO_IG = "artursagadzanjans"
SRC_IMAGES = Path(__file__).parent.parent / "Art" / "images"
FACADE_SRC = Path(__file__).parent.parent / "Art" / "4134E9B9-0373-4D88-BF90-FAA35121DF25.JPEG"
# ====================

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
DATA = json.loads((ROOT / "works.json").read_text())
WORKS, MAESTRO = DATA["works"], DATA["maestro"]
ARTISTS = {"vita": "Vita", "amelia": "Amelia", "emilia": "Emilia"}
MEDIA = {"oil": "Oil", "pastel": "Pastel", "watercolour": "Watercolour", "gouache": "Gouache"}
TYPES = {"original": "Original", "interpretation": "Interpretation"}
STATUS = {
    "available": ("Available", "ok"),
    "sold_similar": ("Sold · similar on commission", "re"),
    "gifted_similar": ("Gifted · similar on commission", "re"),
    "gifted": ("Gifted with gratitude", ""),
    "private": ("Family collection", ""),
}
e = html.escape
IG_URL = f"https://www.instagram.com/{INSTAGRAM}/"
DM_URL = f"https://ig.me/m/{INSTAGRAM}"
TEL = "tel:" + PHONE.replace(" ", "")
MAESTRO_URL = f"https://www.instagram.com/{MAESTRO_IG}/"


# ---------- images ----------
def prep_images():
    (OUT / "img" / "t").mkdir(parents=True, exist_ok=True)
    def one(src, slug):
        im = Image.open(src).convert("RGB")
        im.thumbnail((1400, 1400)); im.save(OUT / "img" / f"{slug}.jpg", quality=84, optimize=True, progressive=True)
        r = f"{im.width}/{im.height}"
        im.thumbnail((720, 720)); im.save(OUT / "img" / "t" / f"{slug}.jpg", quality=80, optimize=True, progressive=True)
        return r
    for w in WORKS + MAESTRO:
        w["r"] = one(SRC_IMAGES / w["src"], w["slug"])
    if FACADE_SRC.exists():
        im = Image.open(FACADE_SRC)
        from PIL import ImageOps
        im = ImageOps.exif_transpose(im)
        one_tmp = OUT / "img" / "_facade_src.jpg"; im.convert("RGB").save(one_tmp, quality=95)
        one(one_tmp, "mural-beehive"); one_tmp.unlink()


# ---------- helpers ----------
def mat(w):
    return w.get("medium") in ("pastel", "watercolour", "gouache")

def frame(w, p, big=False, eager=False):
    src = f"{p}img/{w['slug']}.jpg" if big else f"{p}img/t/{w['slug']}.jpg"
    alt = f"{w['title']} — {MEDIA.get(w.get('medium','oil'),'Oil').lower()} painting"
    if w.get("artist"): alt += f" by {ARTISTS[w['artist']]}"
    load = "eager" if eager else "lazy"
    return (f'<div class="frame{" mat" if mat(w) else ""}" style="--r:{w["r"]}"><div class="in">'
            f'<img src="{src}" alt="{e(alt)}" loading="{load}" decoding="async"></div></div>')

def price_html(w):
    if w["status"] != "available": return ""
    return f'<div class="price">€{w["price"]:,}</div>'.replace(",", " ") if w.get("price") else '<div class="price muted">Price on request</div>'

def card(w, p):
    label, cls = STATUS[w["status"]]
    return (f'<a class="card" href="{p}art/{w["slug"]}/" data-artist="{w["artist"]}" data-medium="{w["medium"]}" data-status="{w["status"]}">'
            f'{frame(w, p)}<div class="cap"><h3>{e(w["title"])}</h3>'
            f'<div class="meta">{ARTISTS[w["artist"]]} · {MEDIA[w["medium"]]}{" · " + e(w["size"]) if w.get("size") else ""}</div>'
            f'{price_html(w)}<span class="tag {cls}">{label}</span></div></a>')

def mcard(m, p):
    return (f'<a class="card" href="{MAESTRO_URL}" target="_blank" rel="noopener">{frame(m, p)}<div class="cap">'
            f'<h3>“{e(m["title"])}”</h3><div class="meta">Artūrs Agadžanjans · Oil · {e(m["size"])}</div>'
            f'<span class="tag ok">Available</span></div></a>')

def gridcls(n):
    return "grid c3" if n % 4 and not n % 3 else "grid"

def enquire_url(subject):
    if EMAIL:
        from urllib.parse import quote
        return f"mailto:{EMAIL}?subject={quote(subject)}"
    return DM_URL

NAV = [("gallery/", "Gallery"), ("commissions/", "Commissions"), ("murals/", "Murals & Facades"),
       ("maestro/", "The Maestro"), ("studio/", "The Studio"), ("contact/", "Contact")]

def page(path, title, desc, body, *, depth, current="", jsonld=None, og_image=None, full_title=False):
    p = "../" * depth
    url = SITE + "/" + path
    og = og_image or f"{SITE}/img/{WORKS[0]['slug']}.jpg"
    cur = ' aria-current="page"'
    nav = "".join(f'<a href="{p}{h}"{cur if h == current else ""}>{t}</a>' for h, t in NAV)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>' for j in (jsonld or []))
    t = title if full_title else f"{title} | La Bottega di Vita"
    body_cls = ' class="home"' if path == "" else ""
    contact_bits = [f'<a href="{TEL}">{PHONE}</a>', f'<a href="{IG_URL}" target="_blank" rel="noopener">Instagram @{INSTAGRAM}</a>']
    if EMAIL: contact_bits.insert(0, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Bottega di Vita">
<meta property="og:title" content="{e(t)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{p}assets/fonts/EBGaramond-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/fonts.css">
<link rel="stylesheet" href="{p}assets/site.css">
{ld}
</head>
<body{body_cls}>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="logo" href="{p}" aria-label="La Bottega di Vita, home"><b>LA BOTTEGA DI</b><i>Vita</i></a>
  <button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span><span></span></button>
  <nav class="links" id="menu" aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot band"><div class="wrap">
  <div class="fcols">
    <div><a class="logo" href="{p}"><b>LA BOTTEGA DI</b><i>Vita</i></a><p>Arte è vita. Original paintings, commissions and murals from a family studio in Latvia.</p></div>
    <div><h2>Explore</h2><ul>{"".join(f'<li><a href="{p}{h}">{t}</a></li>' for h, t in NAV[:5])}</ul></div>
    <div><h2>Contact</h2><ul>{"".join(f"<li>{c}</li>" for c in contact_bits)}</ul></div>
    <div><h2>Information</h2><ul><li><a href="{p}privacy/">Privacy policy</a></li><li><a href="{p}contact/">Contact</a></li></ul></div>
  </div>
  <div class="fbase"><span>© 2026 La Bottega di Vita · All artworks and images are protected by copyright.</span><span>Made with love in Latvia</span></div>
</div></footer>
<script src="{p}assets/site.js" defer></script>
</body>
</html>
"""

def write(path, content):
    f = OUT / path / "index.html" if path else OUT / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content)

ORG = {"@context": "https://schema.org", "@type": "Organization", "name": "La Bottega di Vita", "url": SITE + "/",
       "logo": f"{SITE}/assets/favicon.svg", "telephone": PHONE, "sameAs": [IG_URL],
       "description": "Family painting studio in Latvia: original oil, pastel and watercolour paintings, commissions, murals and facades."}

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + u} for i, (n, u) in enumerate(items)]}

CTA = lambda p: f'''<div class="btns"><a class="btn" href="mailto:{EMAIL}">Email {EMAIL}</a><a class="btn ghost" href="{DM_URL}" target="_blank" rel="noopener">Message on Instagram</a><a class="btn ghost" href="{TEL}">Call {PHONE}</a></div>'''


# ---------- pages ----------
def home():
    p = ""
    feat = sorted([w for w in WORKS if w.get("featured")], key=lambda w: w["featured"])[:4]
    avail = [w for w in WORKS if w["status"] == "available"][:4]
    wall = "".join(f'<a href="art/{w["slug"]}/" aria-label="{e(w["title"])}">{frame(w, p, eager=True)}</a>' for w in feat)
    body = f"""
<section class="band hero"><div class="wrap">
  <div class="head">
    <h1 class="mark"><b>LA BOTTEGA DI</b><i>Vita</i><span class="vh">: original paintings and commissions from a family studio</span></h1>
    <div>
      <span class="it">Original paintings from a family studio</span>
      <p class="lead">In Italian, <em>vita</em> means life. In our studio, life speaks through paint: oil, pastel, watercolour and gouache, created by hand by Vita and her daughters Amelia and Emilia.</p>
      <div class="btns"><a class="btn" href="gallery/">View the gallery</a><a class="btn ghost" href="commissions/">Commission a painting</a></div>
    </div>
  </div>
  <div class="wall">{wall}</div>
</div></section>

<section class="band paper"><div class="wrap">
  <div class="split" style="margin-bottom:34px"><div><span class="it">Disponibili</span><h2>Available now</h2></div>
  <p class="lead">Each painting is one of a kind, painted by hand and signed. When a work finds its home, we gladly create a similar one with the same mood for you.</p></div>
  <div class="{gridcls(len(avail))}">{"".join(card(w, p) for w in avail)}</div>
  <div class="btns"><a class="btn ghost" href="gallery/">See all works</a></div>
</div></section>

<section class="band dark"><div class="wrap split">
  <div><span class="it">Arte è vita</span><h2>Art is the language of life</h2><hr class="rule">
  <p>In Renaissance Italy a <em>bottega</em> was a workshop where a master worked alongside apprentices: they learned, copied the great masters and slowly found a hand of their own. Ours is such a workshop, with three hands in one family.</p></div>
  <div class="three" style="grid-template-columns:repeat(2,minmax(0,1fr))">
    <div><span class="fleuron">❦</span><h3>Art brings people together</h3><p class="muted">A painting starts conversations, draws a family closer and makes a stranger suddenly understood.</p></div>
    <div><span class="fleuron">❦</span><h3>Feelings find their place</h3><p class="muted">What is hard to say can be painted. Colour calms, frees and sets emotions in order.</p></div>
    <div><span class="fleuron">❦</span><h3>A window to the soul</h3><p class="muted">Every work is a quiet letter from within: what we see, what we dream of and what we love.</p></div>
    <div><span class="fleuron">❦</span><h3>Answers at the easel</h3><p class="muted">At the easel, answers appear: about ourselves, our family, our work and how we live with others.</p></div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <div class="three">
    <a class="path" href="gallery/"><span class="fleuron">❦</span><h3>Original paintings</h3><p class="muted">Oil, pastel, watercolour and gouache: landscapes, the sea, Venice, animals and still life.</p><span class="it" style="font-size:18px">Explore the gallery →</span></a>
    <a class="path" href="commissions/"><span class="fleuron">❦</span><h3>Commissions</h3><p class="muted">A painting made for you: a place you love, the sea, flowers, animals, or a piece for your office.</p><span class="it" style="font-size:18px">How it works →</span></a>
    <a class="path" href="murals/"><span class="fleuron">❦</span><h3>Murals &amp; facades</h3><p class="muted">We bring walls, doors and garden houses to life with hand-painted murals.</p><span class="it" style="font-size:18px">See murals →</span></a>
  </div>
</div></section>

<section class="band paper"><div class="wrap">
  <div class="split" style="margin-bottom:34px"><div><span class="it">Il maestro della bottega</span><h2>The Maestro</h2></div>
  <p class="lead">Every true bottega has its master. Ours is the painter <strong>Artūrs Agadžanjans</strong>, from a distinguished family of Latvian artists. His original paintings are available too.</p></div>
  <div class="grid c3">{"".join(mcard(m, p) for m in MAESTRO[:3])}</div>
  <div class="btns"><a class="btn ghost" href="maestro/">Meet the Maestro</a></div>
</div></section>

<section class="band walnut"><div class="wrap narrow">
  <span class="it">Scriveteci</span><h2>Found a painting you love?</h2><hr class="rule">
  <p class="lead">Tell us which work caught your eye, or what you would like us to paint. Only a small part of our work is shown here, so just ask about the theme you are looking for.</p>
  {CTA(p)}
</div></section>"""
    site_ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "La Bottega di Vita", "url": SITE + "/"}
    write("", page("", "La Bottega di Vita — Original Paintings & Commissions from a Family Studio",
          "Original oil, pastel and watercolour paintings by a family studio in Latvia. Hand-painted, one of a kind, with commissions, murals and facades.",
          body, depth=0, jsonld=[ORG, site_ld], full_title=True))


def gallery():
    p = "../"
    chips = lambda key, opts: "".join(f'<button type="button" class="chip" data-f="{key}" data-v="{v}" aria-pressed="{"true" if v == "all" else "false"}">{t}</button>' for v, t in opts)
    used_media = [m for m in MEDIA if any(w["medium"] == m for w in WORKS)]
    used_art = [a for a in ARTISTS if any(w["artist"] == a for w in WORKS)]
    body = f"""
<section class="band"><div class="wrap">
  <span class="it">La galleria</span><h1>Gallery</h1><hr class="rule">
  <p class="lead">Original paintings from our family studio. Every work is painted by hand and signed. This is only a part of what we have made, so if you are looking for a particular theme, just ask.</p>
  <div class="filters" role="group" aria-label="Filter paintings">
    <fieldset><legend>Medium</legend>{chips("medium", [("all", "All")] + [(m, MEDIA[m]) for m in used_media])}</fieldset>
    <fieldset><legend>Artist</legend>{chips("artist", [("all", "All")] + [(a, ARTISTS[a]) for a in used_art])}</fieldset>
    <fieldset><legend>Show</legend>{chips("status", [("all", "All works"), ("available", "Available only")])}</fieldset>
  </div>
  <div class="grid" id="gallery">{"".join(card(w, p) for w in WORKS)}</div>
  <p class="empty" id="empty" hidden>No paintings match these filters yet. Ask us, we may have more at the studio.</p>
</div></section>"""
    items = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/art/{w['slug']}/"} for i, w in enumerate(WORKS)]}
    write("gallery", page("gallery/", "Gallery of Original Paintings",
          "Browse original oil, pastel, watercolour and gouache paintings by Vita, Amelia and Emilia. Hand-painted, signed, one of a kind.",
          body, depth=1, current="gallery/", jsonld=[items, crumbs([("Home", ""), ("Gallery", "gallery/")])]))


def artwork(w, idx):
    p = "../../"
    label, cls = STATUS[w["status"]]
    facts = [("Artist", ARTISTS[w["artist"]]), ("Medium", MEDIA[w["medium"]]), ("Type", TYPES[w["type"]])]
    if w.get("size"): facts.append(("Size", w["size"]))
    if w.get("year"): facts.append(("Year", str(w["year"])))
    facts.append(("Status", label))
    subj = f"Painting: {w['title']}"
    if w["status"] == "available":
        if w.get("price") and w.get("stripe"):
            buy = f'<p class="bigprice">€{w["price"]}</p><div class="btns"><a class="btn" href="{e(w["stripe"])}">Buy now</a><a class="btn ghost" href="{enquire_url(subj)}" target="_blank" rel="noopener">Ask a question</a></div>'
        elif w.get("price"):
            buy = f'<p class="bigprice">€{w["price"]}</p><div class="btns"><a class="btn" href="{enquire_url(subj)}" target="_blank" rel="noopener">Reserve this painting</a></div>'
        else:
            buy = f'<p class="bigprice muted" style="font-size:24px">Price on request</p><div class="btns"><a class="btn" href="{enquire_url(subj)}" target="_blank" rel="noopener">Enquire about this painting</a><a class="btn ghost" href="{TEL}">Call us</a></div>'
    elif "similar" in w["status"]:
        buy = f'<p>This painting has found its home. We would be glad to create a similar work with the same mood for you.</p><div class="btns"><a class="btn" href="{p}commissions/">Commission a similar painting</a></div>'
    else:
        buy = f'<p>This painting stays with family and friends. We can create something in the same spirit for you.</p><div class="btns"><a class="btn ghost" href="{p}commissions/">Commission a painting</a></div>'
    related = [x for x in WORKS if x is not w and (x["medium"] == w["medium"] or x["artist"] == w["artist"])][:3]
    if len(related) < 3: related += [x for x in WORKS if x is not w and x not in related][:3 - len(related)]
    body = f"""
<section class="band"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{p}">Home</a> › <a href="{p}gallery/">Gallery</a> › {e(w["title"])}</nav>
  <div class="art">
    {frame(w, p, big=True, eager=True)}
    <div>
      <span class="it">{MEDIA[w["medium"]]} · {ARTISTS[w["artist"]]}</span>
      <h1>{e(w["title"])}</h1>
      <hr class="rule">
      <p class="lead">{e(w["desc"])}</p>
      <dl class="facts">{"".join(f"<dt>{k}</dt><dd>{e(v)}</dd>" for k, v in facts)}</dl>
      {buy}
    </div>
  </div>
</div></section>
<section class="band paper"><div class="wrap">
  <span class="it">Altre opere</span><h2>You may also like</h2><hr class="rule">
  <div class="grid c3">{"".join(card(x, p) for x in related)}</div>
</div></section>"""
    art = {"@context": "https://schema.org", "@type": "VisualArtwork", "name": w["title"], "description": w["desc"],
           "image": f"{SITE}/img/{w['slug']}.jpg", "url": f"{SITE}/art/{w['slug']}/",
           "artMedium": MEDIA[w["medium"]], "artform": "Painting",
           "creator": {"@type": "Person", "name": ARTISTS[w["artist"]]},
           "publisher": {"@type": "Organization", "name": "La Bottega di Vita"}}
    if w.get("year"): art["dateCreated"] = str(w["year"])
    if w["status"] == "available" and w.get("price"):
        art["offers"] = {"@type": "Offer", "price": w["price"], "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "url": f"{SITE}/art/{w['slug']}/"}
    desc = f"{w['title']}: original {MEDIA[w['medium']].lower()} painting by {ARTISTS[w['artist']]}, La Bottega di Vita. {w['desc']}"[:300]
    write(f"art/{w['slug']}", page(f"art/{w['slug']}/", f"{w['title']} — {MEDIA[w['medium']]} Painting by {ARTISTS[w['artist']]}", desc, body,
          depth=2, jsonld=[art, crumbs([("Home", ""), ("Gallery", "gallery/"), (w["title"], f"art/{w['slug']}/")])],
          og_image=f"{SITE}/img/{w['slug']}.jpg"))


def commissions():
    p = "../"
    sim = [w for w in WORKS if "similar" in w["status"]][:3]
    body = f"""
<section class="band"><div class="wrap split">
  <div><span class="it">Su commissione</span><h1>A painting made for you</h1><hr class="rule"></div>
  <div><p class="lead">Did a painting you loved already find its home? We will create a similar work with the same mood. Even better, let us paint something new from your idea, a photograph of a place you love, or simply a feeling. In oil, pastel or watercolour.</p>
  <p class="note">The works on this site show the themes we paint; there are many more at the studio. Tell us what interests you and we will show you what is available.</p></div>
</div></section>
<section class="band paper"><div class="wrap">
  <span class="it">Come lavoriamo</span><h2>How it works</h2><hr class="rule">
  <ol class="steps">
    <li><h3>Your idea</h3><p class="muted">Tell us what you would like: a theme, a place, a mood, a room it will hang in.</p></li>
    <li><h3>Size &amp; medium</h3><p class="muted">Together we choose the size and the medium: oil, pastel or watercolour. You receive a price before we begin.</p></li>
    <li><h3>We paint</h3><p class="muted">Your painting is created by hand in our studio. We share how it is coming along.</p></li>
    <li><h3>It is yours</h3><p class="muted">Signed and ready to hang in its new home, or to give as a gift.</p></li>
  </ol>
</div></section>
<section class="band"><div class="wrap split">
  <div><span class="it">Idee</span><h2>Ideas we love to paint</h2><hr class="rule"></div>
  <ul class="ideas">
    <li>A landscape from your favourite journey</li><li>The sea, water and light</li>
    <li>Animals and birds</li><li>Flowers and still life</li>
    <li>A painting for your office</li><li>Anything you can imagine: let us try to capture it</li>
  </ul>
</div></section>
{f'<section class="band paper"><div class="wrap"><span class="it">Come questi</span><h2>Similar works on commission</h2><hr class="rule"><div class="grid c3">{"".join(card(w, p) for w in sim)}</div></div></section>' if sim else ""}
<section class="band walnut"><div class="wrap split">
  <div class="gift"><h3>Gift card</h3><p>Not sure what to choose? Give a gift card for a commissioned painting. The recipient chooses the theme, medium and size, and together we create a work that is truly theirs.</p></div>
  <div><span class="it">Cominciamo</span><h2>Let's begin</h2><hr class="rule"><p class="lead">Send us a message with your idea; a photo or a few words are enough.</p>{CTA(p)}</div>
</div></section>"""
    svc = {"@context": "https://schema.org", "@type": "Service", "name": "Commissioned paintings", "provider": {"@type": "Organization", "name": "La Bottega di Vita"},
           "serviceType": "Painting commission", "description": "Hand-painted commissioned paintings in oil, pastel or watercolour, and gift cards."}
    write("commissions", page("commissions/", "Commission a Painting — Oil, Pastel & Watercolour",
          "Commission a hand-painted original in oil, pastel or watercolour: a favourite place, the sea, flowers, animals or a piece for your office. Gift cards available.",
          body, depth=1, current="commissions/", jsonld=[svc, crumbs([("Home", ""), ("Commissions", "commissions/")])]))


def murals():
    p = "../"
    m = {"slug": "mural-beehive", "title": "Beehive mural", "r": "4280/5217"}
    if (OUT / "img" / "mural-beehive.jpg").exists():
        with Image.open(OUT / "img" / "mural-beehive.jpg") as im: m["r"] = f"{im.width}/{im.height}"
    body = f"""
<section class="band"><div class="wrap split">
  <div><span class="it">Pittura murale</span><h1>Murals &amp; facades</h1><hr class="rule">
  <p class="lead">A painting does not have to hang on a wall: it can be the wall. We hand-paint murals on facades, walls, doors and garden houses, bringing colour and a story to everyday places.</p>
  <p>Every mural is designed for its place: we look at the surface, the light and the people who will live with it, and agree on the design and price before we begin.</p>
  {CTA(p)}</div>
  <figure style="margin:0">{frame(m, p, big=True)}<figcaption class="meta" style="margin-top:10px">A bee and its hive painted on the door of a garden house.</figcaption></figure>
</div></section>
<section class="band paper"><div class="wrap narrow">
  <span class="it">Idee</span><h2>Where a mural brings joy</h2><hr class="rule">
  <ul class="ideas"><li>House and garden-house facades</li><li>Doors, gates and fences</li><li>Children's rooms</li><li>Cafés, shops and offices</li></ul>
  <p class="muted" style="margin-top:20px">More photographs of our murals are coming soon.</p>
</div></section>"""
    write("murals", page("murals/", "Hand-Painted Murals & Facades",
          "Hand-painted murals on facades, walls, doors and garden houses by La Bottega di Vita, a family painting studio in Latvia.",
          body, depth=1, current="murals/", jsonld=[crumbs([("Home", ""), ("Murals & Facades", "murals/")])],
          og_image=f"{SITE}/img/mural-beehive.jpg"))


def maestro():
    p = "../"
    n = len(MAESTRO)
    more = f'<a class="path" href="{MAESTRO_URL}" target="_blank" rel="noopener" style="display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;aspect-ratio:3/4"><span class="fleuron">❦</span><h3>More works by the Maestro</h3><span class="it" style="font-size:18px">@{MAESTRO_IG} on Instagram →</span></a>'
    body = f"""
<section class="band dark"><div class="wrap split">
  <div><span class="it">Il maestro della bottega</span><h1>The Maestro</h1><hr class="rule"></div>
  <div><p class="lead">Every true <em>bottega</em> has its master. Ours is the painter <strong>Artūrs Agadžanjans</strong>, with whom we learn to see light, colour and the movement of the brush.</p>
  <p>Artūrs is a painter and art teacher from a distinguished family of artists. His grandfather, <strong>Levons Agadžanjans</strong> (1940–1999), was one of the most prolific form designers of the Riga Porcelain Factory, and the Riga Porcelain Museum has dedicated a book to his work. The family's porcelain tradition lives on in Gajana Agadžanjana, who paints porcelain and has created decorations for Levons's forms.</p>
  <p>In Artūrs's landscapes the sea breathes, meadows bloom and winter glows: bold, generous strokes and living light.</p>
  <p class="note">All works shown here are originals by the Maestro, and all are available. Contact Artūrs directly on Instagram, or through us.</p></div>
</div></section>
<section class="band"><div class="wrap">
  <div class="grid">{"".join(mcard(m, p) for m in MAESTRO)}{more if n % 4 else ""}</div>
  <div class="btns"><a class="btn" href="{MAESTRO_URL}" target="_blank" rel="noopener">Artūrs on Instagram</a><a class="btn ghost" href="{DM_URL}" target="_blank" rel="noopener">Ask us about his work</a></div>
</div></section>"""
    person = {"@context": "https://schema.org", "@type": "Person", "name": "Artūrs Agadžanjans", "jobTitle": "Painter and art teacher", "sameAs": [MAESTRO_URL]}
    write("maestro", page("maestro/", "The Maestro — Artūrs Agadžanjans, Painter",
          "Original oil paintings by Latvian painter Artūrs Agadžanjans, the maestro of La Bottega di Vita: landscapes, the sea and winter scenes, all available.",
          body, depth=1, current="maestro/", jsonld=[person, crumbs([("Home", ""), ("The Maestro", "maestro/")])],
          og_image=f"{SITE}/img/{MAESTRO[0]['slug']}.jpg"))


def studio():
    p = "../"
    pick = lambda a: next((w for w in WORKS if w["artist"] == a), None)
    people = [("Vita", "vita", "Founder of the studio. Vita paints in oil and pastel: still life, the sea, Venice and animals, with warmth and texture you want to touch."),
              ("Amelia", "amelia", "Amelia paints in oil. She learns as the bottega apprentices did, from the great masters, while finding a hand of her own."),
              ("Emilia", "emilia", "Emilia works in watercolour and gouache, with humour and a fairy-tale imagination.")]
    cols = ""
    for name, a, text in people:
        w = pick(a)
        cols += f'<div>{frame(w, p) if w else ""}<h3 style="margin-top:18px">{name}</h3><p class="muted">{text}</p></div>'
    body = f"""
<section class="band"><div class="wrap split">
  <div><span class="it">La bottega</span><h1>The Studio</h1><hr class="rule"></div>
  <div><p class="lead">In Renaissance Italy a <em>bottega</em> was a workshop where a master worked alongside apprentices. They learned, copied the great masters and slowly found a hand of their own. <em>La Bottega di Vita</em> means both "Vita's workshop" and "the workshop of life".</p>
  <p>We are a mother and two daughters painting together in Latvia. For us art is a language: it brings people together, helps put feelings into words, and often answers questions about ourselves, our family, our work and life with others.</p></div>
</div></section>
<section class="band paper"><div class="wrap">
  <span class="it">Tre mani</span><h2>Three hands, one family</h2><hr class="rule">
  <div class="three">{cols}</div>
</div></section>
<section class="band"><div class="wrap split">
  <div><span class="it">Originali e interpretazioni</span><h2>What we make</h2><hr class="rule"></div>
  <div class="three" style="grid-template-columns:repeat(2,minmax(0,1fr))">
    <div><h3>Originals</h3><p class="muted">Our own ideas and compositions, each painted once.</p></div>
    <div><h3>Interpretations</h3><p class="muted">Inspired by a motif we love, re-imagined with our own details and character.</p></div>
    <div><h3>Commissions</h3><p class="muted">Works created for you, from your idea, place or feeling.</p></div>
    <div><h3>Family collection</h3><p class="muted">Some works stay at home or have been gifted with gratitude to the people who support us. We can create something similar for you.</p></div>
  </div>
</div></section>"""
    write("studio", page("studio/", "The Studio — A Family of Painters",
          "La Bottega di Vita is a family painting studio: Vita and her daughters Amelia and Emilia paint original works in oil, pastel, watercolour and gouache.",
          body, depth=1, current="studio/", jsonld=[crumbs([("Home", ""), ("The Studio", "studio/")])]))


def contact():
    p = "../"
    rows = ""
    if EMAIL: rows += f'<dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>'
    rows += f'<dt>Phone</dt><dd><a href="{TEL}">{PHONE}</a></dd><dt>Instagram</dt><dd><a href="{IG_URL}" target="_blank" rel="noopener">@{INSTAGRAM}</a></dd><dt>Studio</dt><dd>Latvia</dd>'
    body = f"""
<section class="band walnut"><div class="wrap split">
  <div><span class="it">Scriveteci</span><h1>Contact</h1><hr class="rule">
  <p class="lead">Ask about a painting, a commission, a mural or a gift card. Tell us which theme interests you; we have many more works than are shown here.</p>{CTA(p)}</div>
  <div class="card2"><span class="it">Biglietto da visita</span><h3>La Bottega di Vita</h3><dl>{rows}</dl></div>
</div></section>"""
    write("contact", page("contact/", "Contact", "Contact La Bottega di Vita about original paintings, commissions, murals and gift cards.",
          body, depth=1, current="contact/", jsonld=[ORG, crumbs([("Home", ""), ("Contact", "contact/")])]))


def privacy():
    p = "../"
    body = f"""
<section class="band"><div class="wrap narrow legal">
  <span class="it">Privacy</span><h1>Privacy policy</h1><hr class="rule">
  <p class="muted">Last updated: 18 December 2026</p>
  <p>This policy explains how La Bottega di Vita ("we", "us") handles personal data when you visit labottegadivita.com or contact us. We respect your privacy and collect as little as possible.</p>
  <h2>Who is responsible</h2>
  <p>The data controller is La Bottega di Vita, a family painting studio in Latvia. You can reach us at <a href="mailto:{EMAIL}">{EMAIL}</a> or {PHONE}.</p>
  <h2>Visiting the website</h2>
  <p>We do not use cookies, analytics, advertising trackers or social media plugins. Fonts are served from our own website, not from third parties.</p>
  <p>The website is hosted by GitHub Pages (GitHub, Inc.). Like every web server, it automatically processes technical data such as your IP address, browser type and the time of your visit, to deliver the pages and keep them secure. We do not use this data to identify you. See the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" target="_blank" rel="noopener">GitHub Privacy Statement</a>.</p>
  <h2>When you contact us</h2>
  <p>If you email, call or message us on Instagram, we use your name, contact details and message only to answer you, discuss a painting or commission, and arrange a sale or delivery. Legal basis: steps at your request before a contract, and performance of a contract (GDPR Art. 6(1)(b)).</p>
  <p>Email is forwarded by our domain provider Namecheap to our email inbox. Instagram messages are processed by Meta under its own privacy policy.</p>
  <h2>Buying a painting</h2>
  <p>If you buy a painting, we keep the details needed for the sale, delivery and accounting (name, address, contact details, what you bought and the price). We keep accounting records as long as Latvian law requires. Online payments, when offered, are processed by the payment provider; we never see or store your card details.</p>
  <h2>How long we keep data</h2>
  <p>Messages that do not lead to a purchase are deleted within 2 years. Sales records are kept for the period required by law.</p>
  <h2>Your rights</h2>
  <p>You have the right to access, correct or delete your data, to restrict or object to its use, and to data portability. Write to <a href="mailto:{EMAIL}">{EMAIL}</a> and we will answer within one month. You may also lodge a complaint with the Latvian Data State Inspectorate (Datu valsts inspekcija, <a href="https://www.dvi.gov.lv" target="_blank" rel="noopener">www.dvi.gov.lv</a>).</p>
  <h2>Images and copyright</h2>
  <p>All paintings and photographs on this website are protected by copyright. Please do not copy or reuse them without our written permission.</p>
  <h2>Changes</h2>
  <p>We may update this policy. The date at the top shows the latest version.</p>
</div></section>"""
    write("privacy", page("privacy/", "Privacy Policy", "How La Bottega di Vita handles personal data: no cookies, no tracking, and contact data used only to answer you.",
          body, depth=1, jsonld=[crumbs([("Home", ""), ("Privacy policy", "privacy/")])]))


def extras():
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    urls = ["", "gallery/", "commissions/", "murals/", "maestro/", "studio/", "contact/", "privacy/"] + [f"art/{w['slug']}/" for w in WORKS]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    nf = page("404.html", "Page not found", "This page does not exist.",
              f'<section class="band"><div class="wrap narrow"><span class="it">Oops</span><h1>This page has wandered off</h1><hr class="rule"><p class="lead">Perhaps it was sold, or moved to a new wall.</p><div class="btns"><a class="btn" href="{SITE}/">Back to the studio</a><a class="btn ghost" href="{SITE}/gallery/">Gallery</a></div></div></section>', depth=0)
    (OUT / "404.html").write_text(nf.replace('href="assets/', f'href="{SITE}/assets/').replace('src="assets/', f'src="{SITE}/assets/'))
    (OUT / ".nojekyll").write_text("")
    (OUT / "CNAME").write_text("labottegadivita.com\n")


if __name__ == "__main__":
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    prep_images()
    home(); gallery(); commissions(); murals(); maestro(); studio(); contact(); privacy()
    for i, w in enumerate(WORKS): artwork(w, i)
    extras()
    print("built", sum(1 for _ in OUT.rglob("*.html")), "pages")
