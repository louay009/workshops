# Workshops

Code from workshops I gave and took at ESTIN, kept here for reference.

## 📁 [python-web-recon](python-web-recon)

Material from **Introduction to Python Scripting for Web Application Reconnaissance** (NexLabs, Nexus Security Club, Mar 2025).

Small, progressively-built crawlers that walk a site and turn it into a sitemap:

- `pre/spider.py` — the starting point: fetch a page, print its links
- `pre/secondphase.py`, `pre/thirdphase.py` — recursive crawling and form discovery
- `obsweb.py` — writes the sitemap to Markdown/text as it crawls, with an optional keyword filter
- `largecode.py` — organises discovered URLs by directory structure, grouping endpoints that share query parameters (Obsidian-friendly output)

```bash
pip install requests beautifulsoup4
python obsweb.py
```

## 📁 [react-basics](react-basics)

A React + Vite sandbox from a front-end workshop: small components covering state, lists, counters, a board and routing.

```bash
cd my-app
npm install
npm run dev
```

> Teaching material — intentionally small and incremental.
