# SBS 2.4 / publication design record

**2026-12-08 · English + Bahasa Indonesia · Runtime remains 2.0.0**

This record describes original publication work, not aesthetic approval or proof of a successful remote deployment. The current technical results belong in [TEST-REPORT.md](TEST-REPORT.md); operational steps are in [Publishing](PUBLISHING.en-US.md).

## Research before implementation

| Source inspected | What informed SBS | What was not claimed/copied |
|---|---|---|
| [Google: multilingual sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites?hl=en) | Actual locale URLs and translated static content; explicit language links, no automatic browser/IP redirect. | No ranking/indexing guarantee; a JS-only language toggle was not treated as localized SEO. |
| [Google: localized versions](https://developers.google.com/search/docs/specialty/international/localized-versions?hl=en) | Reciprocal absolute hreflang including self, plus x-default and self-canonical URLs. | No claim that repeating all three hreflang mechanisms adds SEO benefit. |
| [GitHub: custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) | Separate verified build/artifact/deployment; official Pages actions and narrowly separated permissions. | No assumption that compiling locally enables Pages or proves deployment. |
| [GitHub: theme-aware README images](https://github.blog/developer-skills/github/how-to-make-your-images-in-markdown-on-github-adjust-for-dark-mode-and-light-mode/) | Native `<picture>` light/dark sources with fallback images. | Mechanism only; no GitHub/Supabase/Vercel branding copied. |
| [Vercel Skills README](https://github.com/vercel-labs/skills/blob/main/README.md) | Clear installation hierarchy, explicit agents, and truthful host/tool prerequisites. | Markdown hierarchy was inspected, not a visual audit of its logo. Installation does not provision image tools. |
| [Supabase README](https://github.com/supabase/supabase/blob/master/README.md) | Product proposition → real capabilities → visual evidence → documentation. | Markdown structure was inspected; no claim of rendered visual inspection or copied brand identity. |
| [web.dev: fetch priority](https://web.dev/articles/fetch-priority) | Discoverable lead image, selective high priority/preload, deferred below-fold/hidden media. | No measured CWV score or universal performance promise. |
| [W3C: language preferences](https://www.w3.org/International/questions/qa-lang-priorities) | Explicit BCP-47 editions; browser preference is not identity/geolocation. | No location inference, cookie, or language-detection redirect. |

The prior 2026 design/navigation research and exact inspection limitations remain in [2.3](LANDING-2.3.md), [2.2](LANDING-2.2.md), and [Design direction](DESIGN-DIRECTION.md). A date in a source is not an assertion that every pattern originated that year.

## Original design decisions

- **A studio identity, not a documentation template.** The SBS condensed wordmark is enclosed in printer's-register corners. Neutral paper/ink supports the work; lime is an accent, not a user brand default.
- **One proposition in two voices:** “Brand first. Always.” / “Brand dulu. Selalu.” Public copy explains the creative workflow, actual tools, consent, and real review instead of presenting internal release notes as marketing.
- **Evidence before badges.** README covers compose the existing posters into an original editorial spread. A ten-work contact sheet shows the two families without implying clients, commercial shoots, or approved campaign work.
- **Two visual systems remain separate.** The full source artworks and their palettes are unchanged. Covers/social previews reuse those studies; no third-party visual, screenshot, new photo, or uploaded reference was imported for publication.
- **A useful briefing desk.** Sections 03/04 retain their identity-proof/dispatch arrangement and underlying consent gates. Small responsive type/grid adjustments let the rewritten copy fit at 320px instead of clipping or hiding it.
- **Native modality stays usable.** EN/ID controls are available inside the compact navigation and Study Room. Changing locale does not close/reopen the gallery or lose its current artwork/focus model.
- **The large interactive SBS remains.** Only its labels/hints are localized; sampling, physics, particle cap, hover/touch/keyboard, pixel-exact reformation, reduced-motion and static fallback logic remain intact.

## Publication architecture

Paired first-party catalogs contain 449 matching messages each, all 26 real onboarding-question IDs, localized metadata, ten artwork descriptions/alt texts, and an explicitly fictional example. HTML copy is restricted to inline-safe markup; plain labels/metadata reject markup. Embedded JSON escapes HTML-significant characters.

`tools/build_guide.py` renders the Indonesian-default portable HTML with both catalogs and ten images embedded once. `tools/build_site.py` renders an English root plus `/id/`, validates prepared asset hashes, and copies only an explicit public artifact set. The website uses local 320/640/1080 poster sources and three WOFF2 fonts; full original 1080px JPEG bytes are preserved. Font conversion changes format, not glyphs/family names. Font licenses remain distributed.

Locale is presentation state. It does not change user values, the brand-content-language field, consent, candidate JSON bytes, panel, agent/mode, or gallery/hero selection. There is no browser storage, automatic import/approval, external translator, analytics, or automatic form submission. The 52 runtime resources are outside this publication implementation.

Canonical/hreflang, localized metadata, real 1200×630 social cards, factual JSON-LD, sitemap, a noindex portable duplicate, and a bilingual noindex 404 form the SEO layer. A project-subpath robots file cannot control origin-root crawler policy; Search Console/custom-domain configuration is a separate authorized operation.

## Bahasa Indonesia / ringkasan keputusan

Riset resmi mendasari URL bahasa statis, hreflang timbal balik, publikasi Pages melalui artifact terverifikasi, gambar README light/dark, dan prioritas media yang selektif. Struktur README proyek lain dipelajari sebagai hierarki informasi, bukan identitas visual yang disalin.

Identitas register cetak, lockup SBS, sampul editorial, contact sheet, dan social card disusun orisinal dari studi SBS yang sudah ada. Copy publik menjelaskan alur kreatif serta batas tool/consent dengan jelas. Dua keluarga visual tidak dicampur; sepuluh artwork tetap fiktif dan belum disetujui sebagai campaign.

Katalog EN/ID mempunyai 449 key yang sama, termasuk 26 pertanyaan asli. HTML portabel tetap mandiri. Situs web mendapat HTML nyata untuk setiap bahasa, font/gambar lokal yang lebih ringan, dan SEO per bahasa. Pergantian bahasa tidak mereset isian, consent, byte kandidat, panel, dispatch, atau karya terpilih. Gerbang approval, 52 resource runtime, dan gambar sumber tidak diberi approval atau diubah diam-diam.

Laporan teknis bukan approval estetika, dan build lokal bukan bukti deployment. Tidak ada klaim akun/provider berbayar, Search Console, domain kustom, atau publishing Instagram sudah diintegrasikan.
