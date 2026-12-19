# News page source

`news/index.html` and the "Latest news" section of the homepage are **generated**. Do not edit them by hand; edit `news-posts.json` and rebuild:

    python3 news/src/build_news.py

Then commit `news/src/news-posts.json`, `news/index.html` and `index.html` together.

- `news-posts.json` — the 67 posts (2000–2026). Reconstructed on 2026-12-19 from the live page after the November 2026 source was lost; it rebuilds the live page byte-for-byte. Field reference is in the docstring of `build_news.py`.
- `build_news.py` — the generator. Needs Pillow only when a post's `img` points at a source image (`images/...` or `iweb:...`); posts whose `img` is `img/<file>` reuse the file already in `news/img/`.
- `images/` — source images for the 44 posts whose originals survive. The other 21 posts exist only as the resized copies in `news/img/`.
- `history/` — the superseded 56-post JSON and the two earlier generator versions.
- `tools/` — one-off scripts used to fetch images and check links while the page was first built.

This folder is inside the repo so it can never drift from the deployed page again. It is public like everything else on the site.
