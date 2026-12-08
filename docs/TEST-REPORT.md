# SBS 2.4 — technical verification

**2026-12-08 · Runtime 2.0.0 · bilingual landing 2.4.0**

This records the actual local publication candidate. Passing tests is **not aesthetic approval**, brand/style/final approval, or proof that GitHub Pages has deployed. Remote Actions/live-URL checks are a separate publication step.

## Verified results

| Check | Observed result |
|---|---|
| Python regressions | **116 passed** in 17.947s on Python 3.11.18: 62 runtime + 15 portable builder + 14 landing archive + 25 publication tests. |
| Browser regressions | **624 assertions passed**: guide 120 + archive/navigation 199 + bilingual/static publication 305. |
| Browser environment | Playwright 1.65.2 / Chromium, Node.js 22.23.5, Linux headless. |
| Errors / external requests | **0 page errors; 0 automatic external HTTP(S) requests.** Web tests load local same-origin assets; portable tests need no HTTP(S) resources. |
| Localized copy | **449 matching message keys per language**, all 26 real question IDs, metadata, and ten localized artwork records. |
| Public artifact | **50 allowlisted files**; no vault, source tree, tests, uploads, or credentials. |
| Runtime / artwork integrity | **52 runtime resources byte-identical** to the previous staged release; the two original pilots and established photo/poster source files are unchanged. |
| Fictional local demo | Bold 26 checks / Warm 29 checks; both `STYLE_PROBE_READY`, no user style approval, no final export, no paid request. |
| Candidate JSON | Browser-produced unapproved candidate validated against the unchanged brand schema. |
| Documentation | Local file links checked across 13 current guides; bilingual README/installation/workflow/publishing and original theme-aware visual assets. |

Machine-readable results: [Python/build summary](test-results.json), [guide browser](browser-test-results.json), [archive browser](archive-browser-test-results.json), [publication browser](publication-browser-test-results.json).

## What the browser actually exercised

- English static root and Indonesian `/id/`, localized title/description/canonical/social metadata, real translated H1/question bank, and usable static content with JavaScript disabled.
- No browser-language redirect, no storage-based preference, explicit in-place language links, and Back/Forward locale restoration.
- Identical form values, independently selected brand-content language, **four consent values**, candidate JSON bytes, panel, selected agent/mode, hero selection, and open-gallery work before/after language changes.
- Existing validation errors translate their field names; user HTML-like text stays literal; late clipboard completion cannot restore stale-language labels.
- New/saved-brand context, five explicit HEX tokens, color/font/memory guards, contrast threshold, unapproved candidate generation/invalidation, manual clipboard fallback, and truthful dispatch commands.
- All ten works in hero/register/popup; keyboard/roving focus, native focus containment/return, Escape/backdrop, modal scroll locks, tablet/desktop resize, real Chromium touch swipes and vertical scroll, no autoplay, and unchanged artwork bytes/palettes.
- Actual particle bitmap change, pixel-exact reformation, keyboard/touch interaction, offscreen pause, particle/DPR bounds, reduced motion, missing Canvas/metrics, and opaque-origin `allow-scripts` file-viewer behavior.
- Native language switches inside gallery/navigation modality; no forced gallery close/reopen or approval. Header and text-fit checks at **320, 360, 390, 600, 768, 850, 1024, 1100, 1101, 1280, 1440, 1920, 2560px**, with both locales in the publication suite.
- Protected preview rejects source/vault/traversal paths; all automatically fetched public assets stay on the same local origin/base path.

Representative screenshots were visually inspected for desktop hero, phone gallery, tablet gallery/menu, original README cover, and ten-study index. These observations are review evidence, not a user's aesthetic acceptance.

## Build, safety and provenance

The three inline-script controllers plus archive/particles passed syntax checks. Embedded JSON escapes HTML-significant characters; catalogs reject executable markup, event attributes, unsafe protocols, missing/plain-label markup, and parity errors. A regression specifically checks that web image prerendering never overwrites `data-i18n-*` keys with translated attribute values.

Both compilers are standard-library Python. Portable output is byte-reproducible from the current source. Public media is SHA-256 checked; repeated site builds have identical manifests. WOFF2 family/cmap/metrics/variable axes and bundled license copies are checked. SVG brand files are self-contained with unique IDs. Social cards are 1200×630; JPEG publication derivatives have no EXIF personal metadata. Website full-size JPEGs match the original posters byte-for-byte.

| Output | Bytes |
|---|---:|
| Portable HTML | 4,896,109 |
| English static HTML | 342,859 |
| Indonesian static HTML | 342,124 |
| Three web WOFF2 fonts combined | 155,268 |

Portable SHA-256: `bc040efde137cbaee8fdfaf12cfafa33beacb4eb6f5e97327b59b2758983bd98`.

Dependency versions observed locally: Pillow 12.3.0, fontTools 4.69.1, jsonschema 4.26.0. CI declares Python 3.10/3.11/3.12; this local report does not pretend that declaration is an observed remote CI run.

## Boundaries

No paid-provider/proprietary-agent end-to-end test, real-client approval, universal browser/editor guarantee, raster OCR, native Figma/PSD/video delivery, cloud tenancy, analytics, scheduler, or Instagram publishing was verified. SEO metadata is not a ranking/indexing or Core Web Vitals guarantee. Project-subpath robots cannot override origin-root policy.

Git SSH authorization and Pages configuration are separate from the creative approval chain. Repository publication does not approve a real brand, the fictional studies, or batch production. See [Notices](../NOTICE.md) and [Publishing](PUBLISHING.en-US.md).

## Bahasa Indonesia / ringkasan

Build lokal ini lulus **116 tes Python dan 624 pemeriksaan browser**, tanpa page error atau request HTTP(S) eksternal otomatis. Katalog memuat 449 key per bahasa, 26 pertanyaan asli, dan sepuluh karya. Seluruh 52 resource skill serta source pilot/studi lama tetap identik byte.

Pergantian bahasa terbukti menjaga isian, bahasa brand, consent, byte JSON, panel, agent/mode, dan karya aktif. HTML bahasa benar-benar tersedia statis; file portabel tetap mandiri. Demo fiktif berhenti pada `STYLE_PROBE_READY`, tanpa approval gaya/final atau generasi berbayar.

Angka ini bukti teknis, **bukan approval estetika** dan bukan bukti situs sudah live. Pemeriksaan Actions serta URL setelah deployment dilakukan terpisah. [Panduan publikasi](PUBLISHING.id-ID.md). Riwayat hasil 2.3 tersedia di [laporan historis](TEST-REPORT-2.3.md).
