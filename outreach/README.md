# Weekly social posts for the GATE site

- `content.py` holds one week of posts (carousels, Shorts, captions for Instagram, Threads, X, YouTube). Every figure comes from the site's card data (`T` in index.html).
- `render.py` renders carousel slides (1080x1350 PNG) and silent Shorts (1080x1920 MP4) with headless Chrome and ffmpeg into `week1/` next to the script. Needs `playwright` and `/usr/bin/google-chrome`.
- `build_review.py` builds `index.html`, a review page of the week for approval.

Rules: drafts only. Nothing is posted, scheduled or sent without the owner's approval of that week's batch. No paid tools or credits; X posts stay text-only.
