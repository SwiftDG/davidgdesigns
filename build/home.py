"""Builds the home page (index.html) from sections.json, site.json and home.html.

Called by build.py. Every piece is real markup, so with JavaScript off the page is
a plain, complete list of work with links to each full-size image."""
import html, json, os
from urllib.parse import quote

e = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANT_WIDTHS = (480, 800, 1200)

try:
    from PIL import Image
except ImportError:          # the page still builds; it just uses the original files
    Image = None


# ---- responsive variants ------------------------------------------------------
def variant_path(src, w):
    base = os.path.splitext(src[len("img/"):])[0]
    return f"img/_v/{w}/{base}.webp"


def srcset(src, w):
    """Smaller WebP copies sit in img/_v/<width>/. They are made once (needs Pillow)
    and committed, so Vercel serves them as plain files."""
    out = []
    for vw in VARIANT_WIDTHS:
        if vw >= w * 0.92:
            continue
        vp = variant_path(src, vw)
        full = os.path.join(ROOT, vp)
        if not os.path.exists(full) and Image is not None:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with Image.open(os.path.join(ROOT, src)) as im:
                im = im.convert("RGB")
                im = im.resize((vw, round(im.height * vw / im.width)), Image.LANCZOS)
                im.save(full, "WEBP", quality=78, method=6)
        if os.path.exists(full):
            out.append(f"{vp} {vw}w")
    out.append(f"{src} {w}w")
    return ", ".join(out)


def img(p, sizes, eager=False, cls=""):
    """<img> with width/height, srcset and lazy loading. p needs src, w, h, alt."""
    small = srcset(p["src"], p["w"])
    first = small.split(",")[0].split(" ")[0]
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{first}" srcset="{small}" sizes="{sizes}" width="{p["w"]}" '
            f'height="{p["h"]}" {load} alt="{e(p["alt"])}">')


# ---- page parts ---------------------------------------------------------------
def build(sections, site, template):
    pieces, by_src = [], {}
    for s in sections:
        for p in s["pieces"]:
            q = dict(p, cat=s["id"], label=f'{p["brand"]} · {p["cap"]}')
            pieces.append(q)
            by_src[q["src"]] = q

    def piece(src):
        if src not in by_src:
            raise SystemExit(f"site.json names {src}, which is not in sections.json")
        return by_src[src]

    def full_alt(p):
        return p["alt"] if p["alt"] != f'{p["brand"]}: {p["cap"]}' else p["label"]

    def link(p, inner, cls, group, extra=""):
        """A real link to the full image; JS turns it into the lightbox."""
        return (f'<a class="{cls}" href="{p["src"]}" data-group="{group}" data-src="{p["src"]}" '
                f'data-w="{p["w"]}" data-h="{p["h"]}" data-label="{e(p["label"])}"{extra}>{inner}</a>')

    wa_base = site["whatsapp"]

    def wa(text):
        return f'{wa_base}?text={quote(text)}'

    mail = f'mailto:{site["email"]}?subject={quote("Design enquiry")}'

    # hero deck: thumbnails dealt like cards, SignalDesk and NullPoint first
    deck_srcs = [
        "img/signaldesk/SignalDesk_Thumb_Authority.jpg",
        "img/nullpoint/NullPoint_Thumb_YoureWrong.jpg",
        "img/graveshift/Graveshift_Thumb_Night5.jpg",
        "img/signaldesk/SignalDesk_Thumb_Curiosity.jpg",
        "img/blockforge/Blockforge_Thumb_Awakened.jpg",
        "img/nullpoint/NullPoint_Thumb_Glitch.jpg",
    ]
    deck = []
    for i, src in enumerate(deck_srcs):
        p = piece(src)
        inner = img(p, "(min-width: 960px) 44vw, 92vw", eager=(i == 0))
        deck.append(link(p, inner, "card", "deck", f' style="--i:{i}"'))

    # ticker
    items = ["Available for work", f'From {site["from_price"]}']
    if site.get("delivery"):
        items.append(site["delivery"])
    items.append("Lagos → Worldwide")
    tick_once = "".join(f'<span class="tk">{e(t)}</span><span class="bolt" aria-hidden="true">⚡</span>'
                        for t in items)

    # two rails of thumbnails and banners, opposite directions
    rail_a = ["img/signaldesk/SignalDesk_Thumb_Authority.jpg", "img/nullpoint/NullPoint_Thumb_YoureWrong.jpg",
              "img/signaldesk/SignalDesk_Thumb_Curiosity.jpg", "img/nullpoint/NullPoint_Thumb_Glitch.jpg",
              "img/signaldesk/SignalDesk_Thumb_Story.jpg", "img/nullpoint/NullPoint_Thumb_LostOnPurpose.jpg",
              "img/blockforge/Blockforge_Thumb_Awakened.jpg"]
    rail_b = ["img/nullpoint/NullPoint_Banner.jpg", "img/signaldesk/SignalDesk_Banner.jpg",
              "img/graveshift/Graveshift_Thumb_Night5.jpg", "img/lecturenotes/LectureNotes_Thumb_Method.jpg",
              "img/lecturenotes/LectureNotes_Thumb_Mistakes.jpg", "img/lecturenotes/LectureNotes_Thumb_Study.jpg",
              "img/lecturenotes/LectureNotes_Banner.jpg"]

    def rail(srcs, name):
        cells = []
        for src in srcs:
            p = piece(src)
            inner = (img(p, "(min-width: 960px) 440px, 280px") +
                     f'<span class="rcap">{e(p["label"])}</span>')
            cells.append(f'<li>{link(p, inner, "rtile", name)}</li>')
        return "".join(cells)

    # filter chips + grid
    chips = [f'<button type="button" class="chip" data-f="all" aria-pressed="true">'
             f'<span>All</span><sup>{len(pieces)}</sup></button>']
    short = {"youtube": "YouTube &amp; creator kits", "social": "Social &amp; ads",
             "identity": "Brand identity", "print": "Print", "ui": "App &amp; web UI"}
    for s in sections:
        chips.append(f'<button type="button" class="chip" data-f="{s["id"]}" aria-pressed="false">'
                     f'<span>{short.get(s["id"], e(s["title"]))}</span><sup>{len(s["pieces"])}</sup></button>')

    grid = []
    for n, p in enumerate(pieces):
        inner = (f'<span class="tmedia" style="aspect-ratio:{p["w"]}/{p["h"]}">'
                 f'{img(p, "(min-width: 1100px) 400px, (min-width: 620px) 46vw, 92vw")}</span>')
        grid.append(f'<li class="tile" data-cat="{p["cat"]}">{link(p, inner, "tlink", "grid")}'
                    f'<p class="cap"><b>{e(p["brand"])}</b> · {e(p["cap"])}</p></li>')

    # case studies
    drafts = []

    def line(case, key):
        t = case["lines"].get(key, "")
        if t.startswith("DRAFT:"):
            drafts.append(f'{case["brand"]}.{key}')
            t = t[len("DRAFT:"):].strip()
        return f'<p class="why">{e(t)}</p>' if t else ""

    cases = []
    for ci, c in enumerate(site["cases"]):
        logo = piece(c["logo"])
        sw = "".join(
            f'<li class="sw" style="--c:{hexv};--i:{i}"><span class="chipc"></span>'
            f'<b>{e(name)}</b><code>{hexv}</code></li>'
            for i, (name, hexv) in enumerate(c["palette"]))
        thumbs = "".join(f'<li style="--i:{i}">{link(piece(s), img(piece(s), "(min-width: 960px) 38vw, 88vw"), "clink", "case" + str(ci))}</li>'
                         for i, s in enumerate(c["thumbs"]))
        banner = piece(c["banner"])
        frames = [
            f'<section class="frame f-intro" aria-label="{e(c["brand"])} logo">'
            f'<div class="ftxt"><p class="fno">Case 0{ci + 1} / {e(c["kind"])}</p>'
            f'<h3 class="cname" id="case-{ci}-h">{e(c["brand"])}</h3><p class="tag">“{e(c["tagline"])}”</p>{line(c, "logo")}</div>'
            f'<div class="fart">{link(logo, img(logo, "(min-width: 960px) 34vw, 80vw"), "clink logo", "case" + str(ci))}</div></section>',

            f'<section class="frame f-pal" aria-label="{e(c["brand"])} palette">'
            f'<div class="ftxt"><p class="fno">Palette</p>{line(c, "palette")}</div>'
            f'<ul class="swatches">{sw}</ul></section>',

            f'<section class="frame f-thumbs" aria-label="{e(c["brand"])} thumbnails">'
            f'<div class="ftxt"><p class="fno">Thumbnails</p>{line(c, "thumbs")}</div>'
            f'<ul class="fan">{thumbs}</ul></section>',

            f'<section class="frame f-banner" aria-label="{e(c["brand"])} channel banner">'
            f'<div class="ftxt"><p class="fno">Channel banner</p>{line(c, "banner")}</div>'
            f'<div class="fart">{link(banner, img(banner, "(min-width: 960px) 60vw, 92vw"), "clink", "case" + str(ci))}</div></section>',
        ]
        if c.get("posts"):
            posts = "".join(f'<li style="--i:{i}">{link(piece(s), img(piece(s), "(min-width: 960px) 22vw, 60vw"), "clink", "case" + str(ci))}</li>'
                            for i, s in enumerate(c["posts"]))
            frames.append(
                f'<section class="frame f-posts" aria-label="{e(c["brand"])} posts">'
                f'<div class="ftxt"><p class="fno">Posts</p>{line(c, "posts")}</div>'
                f'<ul class="posts">{posts}</ul></section>')
        cases.append(
            f'<article class="case" id="case-{c["brand"].lower()}" aria-labelledby="case-{ci}-h">'
                        f'<div class="pin"><div class="track">{"".join(frames)}</div>'
            f'<div class="cprog" aria-hidden="true"><i></i></div></div></article>')

    # prices
    cards = []
    for i, p in enumerate(site["prices"]):
        price = (f'<p class="amt"><b>{e(p["price"])}</b> <span>{e(p.get("unit", ""))}</span></p>'
                 if p.get("price") else '<p class="amt ask"><b>Ask for a price</b></p>')
        inc = "".join(f"<li>{e(x)}</li>" for x in p.get("includes", []))
        turn = (f'<p class="turn">Ready in {e(p["turnaround"])}</p>' if p.get("turnaround") else "")
        ask = f"Hi David, I'd like a {p['name'].lower()}. Here's what I need:"
        cards.append(
            f'<li class="pcard{" hot" if p.get("featured") else ""}" style="--i:{i}">'
            f'{"<p class=flag>Most asked for</p>" if p.get("featured") else ""}'
            f'<h3>{e(p["name"])}</h3>{price}<ul class="inc">{inc}</ul>{turn}'
            f'<a class="pbtn" href="{e(wa(ask))}">Ask on WhatsApp<span aria-hidden="true"> →</span></a></li>')

    brands = len({p["brand"] for p in pieces})
    out = template
    show = site.get("show_prices", True)
    if not show:     # drop the whole section and its nav link
        i, j = out.index("<!--PRICES-->"), out.index("<!--/PRICES-->") + len("<!--/PRICES-->")
        out = out[:i] + out[j:]
    out = out.replace("<!--PRICES-->", "").replace("<!--/PRICES-->", "")
    out = out.replace("__PRICES_NAV__", '      <a href="#prices">Prices</a>\n' if show else "")
    for key, val in [
        ("__DECK__", "".join(deck)),
        ("__TICKER__", tick_once),
        ("__TICKER_TEXT__", e(" · ".join(items))),
        ("__RAIL_A__", rail(rail_a, "railA")),
        ("__RAIL_B__", rail(rail_b, "railB")),
        ("__CHIPS__", "".join(chips)),
        ("__GRID__", "\n".join(grid)),
        ("__CASES__", "\n".join(cases)),
        ("__PRICES__", "".join(cards)),
        ("__MAIL__", e(mail)),
        ("__EMAIL__", e(site["email"])),
        ("__WA__", e(wa(site["whatsapp_text"]))),
        ("__FROM__", e(site["from_price"])),
        ("__TOTAL__", str(len(pieces))),
        ("__BRANDS__", str(brands)),
    ]:
        out = out.replace(key, val)
    left = [k for k in ("__DECK__", "__GRID__", "__MAIL__") if k in out]
    if left:
        raise SystemExit(f"home.html still has {left}")
    return out, drafts
