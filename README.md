# WebCraft

A responsive static website for WebCraft. HTML, CSS, and small JavaScript files are served directly. A dependency-free Python build adds the scheduled articles that are ready to publish.

## Preview locally

From this folder, run:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Open http://127.0.0.1:4173.

## GitHub Pages

In **Settings → Pages**, select **GitHub Actions** as the source. The Pages workflow runs on pushes to `main` and on demand (`workflow_dispatch`). It keeps the `localwebcraft.com` domain, runs the verification suite, builds `_site/` with `scripts/publish_articles.py`, and deploys it as a single artifact.

The previously queued `_editorial/daily/` template batches were removed on December 18, 2026, and scheduled releases were stopped. All published pages now live directly as static HTML files at the repository root.

The contact form uses the repository’s existing Web3Forms endpoint. Its confirmation page is handled by Web3Forms. The displayed business designs are illustrative concepts, not client work.

Photography: [coffee](https://images.unsplash.com/photo-1509042239860-f550ce710b93) and [plants](https://images.unsplash.com/photo-1416879595882-3373a0480b5b), via Unsplash. Google Fonts supplies Inter; system font fallbacks are included.
