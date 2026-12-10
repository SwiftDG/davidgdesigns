# davidgdesigns

The graphic design work of David Gilbert, deployed on Vercel at
[davidgdesigns.vercel.app](https://davidgdesigns.vercel.app).

## The pages

- **`index.html`, the home page.** One page built to get a creator in a hurry to
  click Email or WhatsApp: kinetic headline with the starting price, an
  availability ticker, two sliding rails of thumbnails, the full work grid with
  filters, two case studies (SignalDesk and NullPoint), prices, and a big contact
  block. Motion is CSS plus vanilla JS (Web Animations API, IntersectionObserver,
  one requestAnimationFrame loop). It respects reduced motion, has a Pause motion
  button, and with JavaScript off it is a plain page where every tile links to
  its full-size image.
- **`floor.html`, the studio floor.** The original draggable canvas, linked from
  the home page footer as "Explore the floor". Drag or scroll to move, ctrl/⌘ +
  scroll or pinch to zoom, click a piece to open it. Its List view toggle is
  remembered in `localStorage` and is also what you get with JavaScript off.

## Editing

Both pages are generated. Do not hand-edit them; edit the sources and rebuild:

```sh
python3 build/build.py
```

- `build/sections.json`: the five sections, in page order, and their pieces.
  Each piece names its concept brand in `brand`; captions read "Brand · caption".
  SignalDesk and NullPoint go first in each section.
- `build/site.json`: home page settings: email, WhatsApp, starting price,
  delivery time for the ticker, the price cards, and the two case studies
  (palette, images, and the short lines on the thinking). The build lists any
  line still marked `DRAFT:` and any card without a price.
- `build/home.html` + `build/home.py`: the home page template and generator.
- `build/template.html`: the floor's shell, CSS and JavaScript.
- `build/build.py`: writes `index.html` and `floor.html`.

Smaller WebP copies of every image live in `img/_v/<width>/`. The build makes any
that are missing if Pillow is installed (`pip install pillow`); commit them. Without
Pillow the build still works and simply uses the original JPGs.

Fonts (Big Shoulders Display and Instrument Sans) load from cdn.jsdelivr.net.

`build/parse.py` is kept only for reference: it is how the original brand list was
first extracted from an earlier version of the page.

## Honesty conventions

Keep these. Every brand and channel here is fictional, self-initiated concept
work, not a paid client project. Do not add work that shows a real person's,
creator's or company's name or logo unless it is labelled as such. Photography
is licensed from Pexels and is not David's own. These statements live in the
home page footer and in the floor's About panel.
