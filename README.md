# victortai.my

Personal website of Victor Tai (REN 26739), The Roof Realty — commercial and industrial property in Johor Bahru.

- `site/` — the built static website (served by Cloudflare Pages, output directory `site`, no build command)
- `site-src/` — generator (`build.py`), styles, listings data (`data/listings.json`) and unit photos (`photos/<hub id>/`)

Market rents and tools: `site-src/market_pages.py` (pages), `site-src/tools.js` (calculators), `site-src/data/market.json` (area totals only).
This repo is public. Never commit listing posts, agent names, phone numbers or group names. Only replace `market.json` with new totals, then run `python3 site-src/build.py`.
