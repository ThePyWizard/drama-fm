# Drama FM website

A plain static site: no framework and no packages. Only the optional Higgsfield script below needs packages.

- `docs/` is the finished site. Host this folder.
- `src/template.html` holds the home page text, styles and script.
- `src/story.html` is the layout of a story page. The build makes one per story in `docs/stories/`.
- `src/stories.json` holds the stories in development: title, synopsis and planned episodes.
- `src/base.css` holds the styles both kinds of page share.
- `src/loader.html` is the opening eye animation.
- `src/scenes.json` holds the captions and timing for each story's voice teaser.
- `src/watch.html` is the vertical video player. The build makes one per series in `docs/watch/`.
- `src/series.json` lists the video series.
- `api/` saves email sign-ups and counts how far viewers get. Vercel runs it.
- `brand/` has the logo and app icons as SVG and PNG.

## Make a change

Edit the files in `src/`, not the pages in `docs/`, then run:

    python build.py
    node test/server.js

Open http://localhost:8000 to check it. Sign-ups and counts made here go to a throwaway store. The report password is `local`.

Test the `api/` files with `node --test test/api.test.js`.

## Add or change a video series

`src/series.json` lists the series. The home page leads with the first one, and each has its player at `/watch/<id>`, so an ad can link straight to it.

- **Put an episode out:** save its video under the name in `src`, such as `docs/videos/same-shoes-1.mp4`, then run `python build.py`. Until the file is there, the site says "Coming soon" and the build tells you so.
- **Swap an episode for a new cut:** save the new file over the old one with the same name. Nothing else changes. To change its picture, do the same in `docs/covers/same-shoes/`.
- **Free episodes:** everything in `docs/` and this repository is public, and old versions stay in the history. The build stops if an episode past the free ones has a `src`.
- **Captions:** if they aren't in the picture, add `"captions": "videos/my-series-1.vtt"`.
- **Teaser:** `teaser` is a short silent clip for the phone at the foot of the home page. It's optional.
- **Covers:** `cover` is the picture with the title on it, for the show and for each episode. `poster` has no words on it and shows while a video loads.

Shrink a video before adding it, so it starts quickly on a phone (about 12 MB for 75 seconds):

    ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out.mp4

To see videos on the site privately first, put them in `preview/media/videos/` with the same names. Then run `python build.py --preview` and `node test/server.js preview/site`. Git ignores `preview/`.

## Higgsfield video test

`main.py` makes one 5-second test video with the Higgsfield API. Every run is billed.

1. Put `HF_KEY=key-id:key-secret` in `.env.local`. Git ignores this file. Never commit the key or use it in `src/` or `docs/`, which are public.
2. Run:

       pip install -r requirements.txt
       python main.py

It prints the video URL, or the reason there isn't one.

## Before launch

- In the Vercel project, open Storage and connect an Upstash Redis store. Until then the email form tells visitors that sign-ups aren't open and saves nothing, and viewing isn't counted.
- Add a `REPORT_PASSWORD` environment variable in the Vercel project, then redeploy. `/api/report` asks for it (any user name) and shows sign-ups and where viewers stop.
- Give the preview deployments a separate store, or none, so tests don't mix with real viewers.
- Publish a privacy notice that covers the saved emails and the random viewer number kept in the browser.
- Confirm the pricing text. "Three episodes free, then unlock" is sample wording.
- Confirm the names, synopses and episodes of the stories in development, which are also samples.

## Put it live

GitHub Pages: Settings, Pages, Deploy from a branch, `main`, folder `/docs`.
Vercel: `vercel.json` already points it at `docs`, so every push to `main` deploys.
Netlify or Cloudflare Pages: no build command, output folder `docs`. The email form, viewing counts and report only work on Vercel.
