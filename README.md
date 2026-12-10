# davidgdesigns

The graphic design work of David Gilbert, deployed on Vercel at
[davidgdesigns.vercel.app](https://davidgdesigns.vercel.app).

## The floor

The site is a single static page. By default it renders as **the floor**: one large
draggable canvas holding every piece, grouped into five sections by what clients
hire for: YouTube and creator kits, Social and ads, Brand identity, Print, and App
and web UI. Drag or
scroll to move, ctrl/⌘ + scroll or pinch to zoom, click a piece to open its case
view. The Index panel and the minimap fly you to a section. The top bar carries the
pitch line, the starting price and the Email and WhatsApp buttons.

A **List view** toggle (remembered in `localStorage`) drops the canvas and renders
the same markup as an ordinary stacked page. That is also what you get with
JavaScript off, so the work is reachable either way. Keyboard: Tab walks the
pieces and brings each into view, arrow keys pan, `+`/`-` zoom, Escape closes.

## Editing

`index.html` is generated. Do not hand-edit it; edit the source and rebuild:

- `build/sections.json`: the five sections, in page order, and their pieces.
  Each piece names its concept brand in `brand`; the caption shows
  "Brand · caption" and the header counts the distinct brands. SignalDesk and
  NullPoint go first in each section.
- `build/template.html`: the page shell, CSS and JavaScript.
- `build/build.py`: computes the floor coordinates and writes `index.html`.

```sh
python3 build/build.py build/sections.json index.html build/template.html
```

`build/parse.py` is kept only for reference: it is how the original brand list was
first extracted from an earlier version of the page.

## Honesty conventions

Keep these. Every brand and channel here is fictional, self-initiated concept
work, not a paid client project. Do not add work that shows a real person's,
creator's or company's name or logo unless it is labelled as such. Photography
is licensed from Pexels and is not David's own. These statements live in the
About panel, which is also the page footer in list view.
