# Search and indexing

- [x] Production-style local build with a synthetic VITE_SITE_URL emitted a canonical and a one-entry sitemap containing the homepage. robots.txt excludes admin and API. Preview metadata included noindex without a sitemap. Application updates titles and removes the canonical on client navigation. Vercel config adds noindex for private, login and tracking paths. Added social tags without official organization claims.
- [ ] Verify the production host, public crawler rendering, HTTP headers, redirects, missing-page HTTP status and canonical handling without JavaScript. A generic SPA fallback can serve home metadata on deep links. Dynamic language selection does not provide distinct hreflang URLs.
- [ ] Verify domain ownership privately in Search Console and Bing Webmaster Tools. Confirm live sitemap.xml and robots.txt, submit only the approved public origin, inspect crawler responses and review coverage after release. No submissions or ranking claims.
