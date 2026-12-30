# Drama FM website

A plain static site: no framework and no packages.

- `docs/` is the finished site. Host this folder.
- `src/template.html` holds the home page text, styles and script.
- `src/story.html` is the layout of a story page. The build makes one per story in `docs/stories/`.
- `src/stories.json` holds every story's title, synopsis and episodes.
- `src/base.css` holds the styles both kinds of page share.
- `src/loader.html` is the opening eye animation.
- `src/scenes.json` holds the captions and timing for each audio sample.
- `src/watch.html` is the vertical video player. The build makes one per series in `docs/watch/`.
- `src/series.json` lists the video series. It's empty until the first one is ready.
- `api/` saves email sign-ups and counts how far viewers get. Vercel runs it.
- `brand/` has the logo and app icons as SVG and PNG.

## Make a change

Edit the files in `src/`, not the pages in `docs/`, then run:

    python build.py
    node test/server.js

Open http://localhost:8000 to check it. Sign-ups and counts made here go to a throwaway store. The report password is `local`.

Test the `api/` files with `node --test test/api.test.js`.

## Add a video series

Put the videos in `docs/videos/`, add the series to `src/series.json` and build. The page is `/watch/<id>`, so an ad can link straight to it.

    [{"id": "my-series", "title": "My Series", "premise": "One line about it.", "poster": "covers/l/my-series.jpg", "free": 3,
      "episodes": [{"title": "First", "src": "videos/my-series-1.mp4"}, {"title": "Second"}]}]

- An episode without `src` shows as "Coming soon". Add `"captions": "videos/my-series-1.vtt"` if the captions aren't in the picture.
- Everything in `docs/` and this repository is public. The build stops if an episode past the free ones has a `src`.
- To try a series privately, put the same list in `preview/series.json` and its videos in `preview/media/` (`"src": "media/1.mp4"`). Then run `python build.py --preview` and `node test/server.js preview/site`. Git ignores `preview/`.

## Before launch

- In the Vercel project, open Storage and connect an Upstash Redis store. Until then the email form tells visitors that sign-ups aren't open and saves nothing, and viewing isn't counted.
- Add a `REPORT_PASSWORD` environment variable in the Vercel project, then redeploy. `/api/report` asks for it (any user name) and shows sign-ups and where viewers stop.
- Give the preview deployments a separate store, or none, so tests don't mix with real viewers.
- Publish a privacy notice that covers the saved emails and the random viewer number kept in the browser.
- Confirm the pricing text. "Three episodes free, then unlock" is sample wording.
- Confirm the story names, synopses, episode names and episode lengths, which are also samples.

## Put it live

GitHub Pages: Settings, Pages, Deploy from a branch, `main`, folder `/docs`.
Vercel: `vercel.json` already points it at `docs`, so every push to `main` deploys.
Netlify or Cloudflare Pages: no build command, output folder `docs`. The email form, viewing counts and report only work on Vercel.
