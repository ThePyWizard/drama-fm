# Drama FM website

A plain static site: no framework and no packages. Only the optional Higgsfield script below needs packages.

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

## Higgsfield video test

`main.py` makes one 5-second test video with the Higgsfield API. Every run is billed.

1. Put `HF_KEY=key-id:key-secret` in `.env.local`. Git ignores this file. Never commit the key or use it in `src/` or `docs/`, which are public.
2. Run:

       pip install -r requirements.txt
       python main.py

It prints the video URL, or the reason there isn't one.

## Before launch

- Set `SIGNUP_URL` in `src/template.html`. Until then the email form tells visitors that sign-ups aren't open and saves nothing.
- Confirm the pricing text. "Three episodes free, then unlock" is sample wording.
- Confirm the story names and episode lengths, which are also samples.

## Put it live

GitHub Pages: Settings, Pages, Deploy from a branch, `main`, folder `/docs`.
Vercel: `vercel.json` already points it at `docs`, so every push to `main` deploys.
Netlify or Cloudflare Pages: no build command, output folder `docs`.
