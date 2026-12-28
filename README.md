# Drama FM website

A plain static site: no framework and no packages.

- `docs/` is the finished site. Host this folder.
- `src/template.html` holds the page text, styles and script.
- `src/loader.html` is the opening eye animation.
- `src/scenes.json` holds the captions and timing for each audio sample.
- `brand/` has the logo and app icons as SVG and PNG.

## Make a change

Edit the files in `src/`, not `docs/index.html`, then run:

    python build.py
    python -m http.server 8000 -d docs

Open http://localhost:8000 to check it.

## Before launch

- Set `SIGNUP_URL` in `src/template.html`. Until then the email form tells visitors that sign-ups aren't open and saves nothing.
- Confirm the pricing text. "Three episodes free, then unlock" is sample wording.
- Confirm the story names and episode lengths, which are also samples.

## Put it live

GitHub Pages: Settings, Pages, Deploy from a branch, `main`, folder `/docs`.
Vercel: `vercel.json` already points it at `docs`, so every push to `main` deploys.
Netlify or Cloudflare Pages: no build command, output folder `docs`.
