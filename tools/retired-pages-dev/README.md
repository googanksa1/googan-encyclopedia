# googan-encyclopedia.pages.dev (retired copy)

- Old Cloudflare Pages project `googan-encyclopedia` (direct upload, 3 Nov 2026 04:17 UTC, no Git link).
- Backup: its 121 live files were checked byte-for-byte (SHA-256, 1 Dec 2026) against git commit `d8e5b02`
  (the first commit of this repository). Hashes: `backup-sha256-d8e5b02.json`.
- Now deployed with `_worker.js` here: each old URL 301s to its counterpart on www.bloggoogan.com
  (107 same path, 11 to the page that replaced them). Rollback: redeploy commit d8e5b02's `site/` folder to that project.

## googan-market-study.pages.dev
- One page (checklist, 214 words). Backup: `market-study-backup/index.html` (SHA-256 matched live copy 1 Dec 2026).
- Content was largely covered by /2025/05/blog-post_31.html; its unique part (6-question checklist incl. imports, gap, assumptions) was rewritten into that article as section #checklist. The company line was restored in the owner-approved form: «خبرة منذ 1996 في دراسات الجدوى للسوق السعودي، وحضور استثماري في المملكة منذ 2013». The translation/ISO 17100 footer line was not carried over (studies and translation are kept separate).
- Deployed `market-study-redirect/_worker.js`: every path 301 -> https://www.bloggoogan.com/2025/05/blog-post_31.html
