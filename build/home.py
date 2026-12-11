"""Builds the home page (index.html) from sections.json, site.json and home.html.

Called by build.py. Every piece is real markup, so with JavaScript off the page is
a plain, complete page: a list of every piece, each linking to its full-size image."""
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


def img(p, sizes, eager=False, cls="", alt=None):
    small = srcset(p["src"], p["w"])
    first = small.split(",")[0].split(" ")[0]
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    if "gl" in cls.split():      # drawn into WebGL, so it must be readable when served from another host
        c += ' crossorigin="anonymous"'
    return (f'<img{c} src="{first}" srcset="{small}" sizes="{sizes}" width="{p["w"]}" '
            f'height="{p["h"]}" {load} alt="{e(p["alt"] if alt is None else alt)}">')


def build(sections, site, template):
    pieces, by_src, brands = [], {}, {}
    for s in sections:
        for p in s["pieces"]:
            q = dict(p, cat=s["id"], label=f'{p["brand"]} · {p["cap"]}')
            pieces.append(q)
            by_src[q["src"]] = q
            b = brands.setdefault(p["brand"], {"name": p["brand"], "pieces": [], "cats": []})
            b["pieces"].append(q)
            if s["id"] not in b["cats"]:
                b["cats"].append(s["id"])

    def piece(src):
        if src not in by_src:
            raise SystemExit(f"site.json names {src}, which is not in sections.json")
        return by_src[src]

    real = set(site.get("real", []))

    def link(p, inner, cls, extra=""):
        """A real link to the full image; JS turns it into the lightbox."""
        return (f'<a class="{cls}" href="{p["src"]}" data-brand="{e(p["brand"])}" data-src="{p["src"]}" '
                f'data-w="{p["w"]}" data-h="{p["h"]}" data-label="{e(p["label"])}"{extra}>{inner}</a>')

    wa_base = site["whatsapp"]

    def wa(text):
        return f'{wa_base}?text={quote(text)}'

    mail = f'mailto:{site["email"]}?subject={quote("Design enquiry")}'

    # ---- featured projects, one per screen -------------------------------------
    feats, layers, dots = [], [], []
    n = len(site["featured"])
    for i, f in enumerate(site["featured"]):
        b = brands.get(f["brand"])
        if not b:
            raise SystemExit(f'featured brand {f["brand"]} has no pieces in sections.json')
        main = piece(f["main"])
        extras = "".join(
            link(piece(s), img(piece(s), "(min-width: 960px) 16vw, 44vw", cls="gl"), f"pex pex{j + 1}",
                 f' data-speed="{(-1, 1.4, -0.6)[j % 3]}"')
            for j, s in enumerate(f.get("extras", [])))
        tag = "Real project" if f["brand"] in real else "Concept"
        style = f'--bg:{f["bg"]};--ink:{f["ink"]};--accent:{f["accent"]}'
        feats.append(
            f'<article class="proj" id="p-{i + 1}" data-i="{i}" style="{style}" aria-labelledby="p-{i + 1}-h">'
            f'<div class="wrap"><div class="ptext"><p class="pno"><span>{i + 1:02d}</span> / {n:02d}</p>'
            f'<h3 class="ptitle" id="p-{i + 1}-h">{e(f["title"])}</h3>'
            f'<p class="pkind">{e(f["kind"])} <span class="ptag">{tag}</span></p>'
            f'<p class="pline">{e(f["line"])}</p>'
            f'<button type="button" class="plink" data-brand="{e(f["brand"])}">See all {len(b["pieces"])} pieces'
            f'<span aria-hidden="true"> →</span></button></div>'
            f'<div class="pmedia">{link(main, img(main, "(min-width: 960px) 52vw, 92vw", cls="gl"), "pmain")}'
            f'{extras}</div></div></article>')
        layers.append(f'<i style="background:{f["bg"]}"></i>')
        dots.append(f'<button type="button" data-to="p-{i + 1}" aria-label="Project {i + 1}: {e(f["title"])}"></button>')

    # ---- index: one row per brand, featured brands first ------------------------
    featured_names = [f["brand"] for f in site["featured"]]
    order = featured_names + [k for k in brands if k not in featured_names]
    rows, previews = [], []
    for i, name in enumerate(order):
        b = brands[name]
        lead = b["pieces"][0]
        for f in site["featured"]:
            if f["brand"] == name:
                lead = piece(f["main"])
        kind = site.get("brands", {}).get(name, "")
        rows.append(
            f'<li class="row" data-cats="{" ".join(b["cats"])}" data-i="{i}">'
            f'<button type="button" class="rbtn" data-brand="{e(name)}">'
            f'<span class="rname">{e(name)}</span><span class="rkind">{e(kind)}</span>'
            f'<span class="rcount">{len(b["pieces"])}</span>'
            f'{img(lead, "96px", cls="rthumb", alt="")}</button></li>')
        previews.append(f'<span>{img(lead, "360px", alt="")}</span>')

    short = {"youtube": "YouTube &amp; creators", "social": "Social, ads &amp; email",
             "identity": "Brand identity", "print": "Print &amp; packaging", "ui": "App &amp; web UI"}
    chips = [f'<button type="button" class="chip" data-f="all" aria-pressed="true">All<sup>{len(pieces)}</sup></button>']
    for s in sections:
        chips.append(f'<button type="button" class="chip" data-f="{s["id"]}" aria-pressed="false">'
                     f'{short.get(s["id"], e(s["title"]))}<sup>{len(s["pieces"])}</sup></button>')

    grid = []
    for p in pieces:
        inner = (f'<span class="tmedia" style="aspect-ratio:{p["w"]}/{p["h"]}">'
                 f'{img(p, "(min-width: 1100px) 400px, (min-width: 620px) 46vw, 92vw")}</span>')
        grid.append(f'<li class="tile" data-cat="{p["cat"]}">{link(p, inner, "tlink")}'
                    f'<p class="cap"><b>{e(p["brand"])}</b> · {e(p["cap"])}</p></li>')

    pic = ('<picture><source type="image/webp" srcset="img/david/David_Gilbert_640.webp 640w, '
           'img/david/David_Gilbert_1100.webp 1100w" sizes="(min-width: 960px) 46vw, 92vw">'
           '<img src="img/david/David_Gilbert_640.jpg" srcset="img/david/David_Gilbert_640.jpg 640w, '
           'img/david/David_Gilbert_1100.jpg 1100w" sizes="(min-width: 960px) 46vw, 92vw" '
           'width="1100" height="1432" fetchpriority="high" decoding="async" '
           'alt="Portrait of David Gilbert"></picture>')
    avatar = ('<img src="img/david/David_Gilbert_640.webp" width="640" height="833" loading="lazy" '
              'decoding="async" alt="">')

    real_note = ""
    if real:
        real_note = f" The {e(', '.join(sorted(real)))} flyers are real work."
    out = template
    for key, val in [
        ("__GREETINGS__", e(json.dumps(site.get("greetings", ["Hello"]), ensure_ascii=False))),
        ("__PORTRAIT__", pic),
        ("__AVATAR__", avatar),
        ("__STATEMENT__", e(site["intro"]["statement"])),
        ("__ASIDE__", e(site["intro"]["aside"])),
        ("__FEATURED__", "\n".join(feats)),
        ("__LAYERS__", "".join(layers)),
        ("__DOTS__", "".join(dots)),
        ("__ROWS__", "\n".join(rows)),
        ("__PREVIEWS__", "".join(previews)),
        ("__CHIPS__", "".join(chips)),
        ("__GRID__", "\n".join(grid)),
        ("__REAL_NOTE__", real_note),
        ("__MAIL__", e(mail)),
        ("__EMAIL__", e(site["email"])),
        ("__WA__", e(wa(site["whatsapp_text"]))),
        ("__PHONE__", e(site.get("phone_display", ""))),
        ("__FROM__", e(site["from_price"])),
        ("__TOTAL__", str(len(pieces))),
        ("__BRANDS__", str(len(brands))),
        ("__NFEAT__", str(n)),
    ]:
        out = out.replace(key, val)
    left = [k for k in ("__FEATURED__", "__GRID__", "__MAIL__", "__ROWS__") if k in out]
    if left:
        raise SystemExit(f"home.html still has {left}")
    return out, []
