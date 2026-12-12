# Changelog

## Landing 2.8.0 / twelve visual families — 2026-12-09

- Added the 12th visual family **Bauhaus / Mod** (`bauhaus-mod`: `#FBF6EA` / `#161412` / `#F2B705`, secondary `#D63B27`) to balance the 4×3 hero selector grid and 6+6 gallery wall (**60 concept studies**, 5 per family).
- Bundled static OFL display font `BricolageGrotesque-ExtraBold.ttf` (`bundled:bricolage`) with full OFL notice (`bricolagegrotesque-OFL.txt`, 18 bundled OFL fonts total) and added `editorial-bauhaus-mod` composition plus `bauhaus` circle signature across `render.py`, `editorial.py`, schemas, style profiles, and example bundles.
- Generated 5 new `1024×1024` RGB photos (`bauhaus-01..05.jpg`, 58 provenance entries total), composed 5 new `1080×1440` posters, updated `build_public_assets.py` (133 derived files + 12-row `study-index.jpg`), `MULAI-DI-SINI.html` (60 artworks), `_site/` (195 files), and bilingual EN/ID locale catalogs (`587` keys each).
- Fixed the hero Style Pack I (`quiet` / `Quiet / Luxe`) active selector contrast in `archive.css` (`--quiet-ink` background with `--quiet-paper` text and `--quiet-accent` bottom rule) and the fallback hero/dialog counts.

## Landing 2.7.0 / eleven visual families — 2026-12-09

- Expanded visual families from 8 to **11** (**55 concept studies**, 5 per family) by adding **Quiet / Luxe** (`quiet-luxe`: `#F4F1EA` / `#1D1B18` / `#B59461`), **Organic / Form** (`organic-form`: `#F4EFE4` / `#232B1E` / `#5B7048`), and **Y2K / Digital Pop** (`y2k-pop`: `#EEF4FF` / `#0B0F2E` / `#00D4FF`).
- Bundled OFL display fonts `CormorantGaramond-SemiBold.ttf` (`bundled:cormorant`), `Fraunces-Bold.ttf` (`bundled:fraunces`), and `ChakraPetch-Bold.ttf` (`bundled:chakra`) with full OFL notices (17 bundled OFL fonts total) and added `editorial-quiet-luxe`, `editorial-organic-form`, and `editorial-y2k-pop` compositions plus `bracket`, `organic`, and `chrome` signatures across `render.py`, `editorial.py`, schemas, style profiles, and example bundles.
- Generated 15 new `1024×1024` RGB photos (`quiet-01..05.jpg`, `organic-01..05.jpg`, `y2k-01..05.jpg`, 53 provenance entries total), composed 15 new `1080×1440` posters, updated `build_public_assets.py` (123 derived files + 11-row `study-index.jpg`), `MULAI-DI-SINI.html` (55 artworks), `_site/` (170 files), `.deck-files` selector grid, and bilingual EN/ID locale catalogs (`574` keys each).
- Verified with all Python `unittest` cases, `examples/demo_run.py`, and all three Playwright Chromium harnesses (`test_guide.cjs`, `test_archive.cjs`, `test_publication.cjs`).

## Landing 2.6.0 / eight visual families — 2026-12-09

- Expanded visual families from 6 to **8** (**40 concept studies**, 5 per family) by adding **Atelier / Plum** (`atelier-plum`: `#3A1026` / `#D9B26F` / `#FBF6EE`) and **Riso / Lilac** (`riso-lilac`: `#E5DBF7` / `#24163D` / `#FF407D`).
- Bundled static OFL display fonts `BodoniModa-Bold.ttf` (`bundled:didone`) and `Syne-ExtraBold.ttf` (`bundled:syne`) with full OFL notices (14 bundled OFL fonts total) and added `editorial-atelier-plum` and `editorial-riso-lilac` compositions plus `hairline` and `halftone` signatures across `render.py`, `editorial.py`, schemas, style profiles, and example bundles.
- Generated 10 new `1024×1024` RGB photos (`atelier-01..05.jpg`, `riso-01..05.jpg`, 38 provenance entries total), composed 10 new `1080×1440` posters, updated `build_public_assets.py` (93 derived files + 8-row `study-index.jpg`), `MULAI-DI-SINI.html` (40 artworks), `_site/` (140 files), 4×2 `.deck-files` selector grid, and bilingual EN/ID locale catalogs (`529` keys each).
- Verified with all 116 Python `unittest` cases, `examples/demo_run.py`, and all three Playwright Chromium harnesses (`test_guide.cjs`, `test_archive.cjs`, `test_publication.cjs`).

## Landing 2.4.0 / runtime 2.0.0 — 2026-12-08

- Publication-ready English and Indonesian copy: 449 matching messages each, full 26-question bank, accessible artwork descriptions, and explicit in-place language switching without losing draft/consent/dispatch/gallery state.
- Actual static English root and Indonesian `/id/`, localized canonical/hreflang/social metadata, factual JSON-LD, sitemap, noindex portable duplicate and bilingual 404.
- Original SBS SVG branding, theme-aware bilingual README covers, ten-study index, local 1200×630 social cards, responsive poster derivatives and WOFF2 fonts with preserved licenses/provenance.
- Professional English/Indonesian README, installation, workflow, publishing and chat-only prompt documentation; public `marvin3dp/sbs` installation commands.
- Allowlisted standard-library Pages builder, protected preview, pinned optional browser-test lockfile, and verified-build/deployment Actions workflow.
- Local QA: 116 Python tests + 624 browser assertions; source/runtime/media integrity preserved. Technical verification does not grant aesthetic/brand/campaign approval or prove remote deployment.
- All 52 skill resources remain runtime 2.0.0. The two pilots and eight additional compositions remain fictional and unapproved; original source artwork is unchanged.

## Landing 2.3 — 2026-12-08 (skill/runtime tetap 2.0.0)

- Original **Studio Index → Study Room** redesign: five numbered desktop destinations, active-location state and a real full-screen phone/tablet index at ≤1100px; not a restyled three-link dropdown.
- Created eight distinct native-tool photographs and eight complete locally composed posters: four additional works per family. Together with the two preserved pilots: **10 works / 5 Bold + 5 Warm**, explicitly unapproved landing studies, not an approved client feed.
- All ten reachable in the hero and section 01 popup; same-family rear prints, manual previous/next, family memory, direct thumbnails, print register, per-work composition notes/status and exact family palette tokens. Each poster JPEG embedded only once.
- Native dialogs, keyboard focus containment/return, Escape, backdrop close, responsive resize cleanup, reduced motion and real touch gestures; horizontal swipe preserves vertical scrolling and the next tap.
- Added separate, reproducible landing compositor and PNG/JPEG/embedded-font editable SVG/layout exports with source-photo provenance. Runtime batches, vaults and approvals are not touched.
- Added 14 Python archive/artwork regressions; browser coverage now includes both retained workflow/particle regressions and a dedicated navigation/archive harness. Optional npm guide test runs both.
- All 52 portable resources, both pilot JPEGs, form HTML/JS, desk CSS, dispatch implementation and particle module preserved byte-for-byte. Source, research limits and checks: `docs/LANDING-2.3.md` / `docs/TEST-REPORT.md`.

## Landing 2.2 — 2026-12-08 (skill/runtime tetap 2.0.0)

- Replaced all of sections 03/04 with the original SBS **Brand File → Studio Dispatch** interface, based on product-specific data/functions rather than copied reference-site layouts.
- New indexed dossier, proper keyboard tabs, live identity proof, explicit type-study label, palette/contrast feedback, focused edit links, permission sheet, full-width JSON drawer and question-index drawers.
- New dispatch label, agent-address selector, stage rail, readable command sheet and honest unexecuted/unimported states. One agent produces only its own install flag; all three remain available.
- Clipboard payloads track the active target/mode; stale feedback cannot overwrite a newly selected mode. Manual command selection works when clipboard is denied.
- Removed old wizard/sidebar/terminal CSS and markup; added modular offline `site/desk.css`. Research and adaptation rationale: `docs/LANDING-2.2.md`.
- Added seven build regressions and expanded browser coverage for the new workflow, all form/dispatch panels, question drawers, agent flags, typed-text safety and opaque-origin sandbox.
- No changes to the 52 portable skill resources, actual pilot files, approval gates, paid generation or publication state. Existing gallery/hero/process/particle implementation retained.

## Landing 2.1 — 2026-12-08 (skill/runtime tetap 2.0.0)

- Full editorial UI rebuild: SBS wordmark, wide masthead, only the two actual pilots in the hero, oversized staggered gallery, dark process stack, redesigned form/install/colophon.
- Shared pilot-derived color tokens for board backgrounds, actual three-color swatches and preview dialogs. Unused bold pink/violet swatches and decorative pink cover removed.
- Centered inline SVG icons with explicit viewBoxes; asterisk in the hero note; symmetric close X; copy feedback retains its icon.
- Oversized SBS footer sampled into real Canvas 2D particles, hover scatter and spring reformation. Keyboard/touch, reduced-motion, missing Canvas/font-metric fallback, offscreen/hidden-tab/idle pause and bounded DPR/point counts.
- Browser coverage for 320–2560px, icon path geometry, exact restored canvas, phone touch and opaque-origin preview sandbox. Eight standard-library build regressions added.
- No change to pilot JPEGs, skill runtime code, approval state, brand memory or generation budget. This is not visual acceptance.

## 2.0.0 — 2026-12-08

Visual rework following rejection of the initial generic/repetitive output. Technical test success was not design approval.

- Separate bold/neon and warm/editorial reference profiles; one new photographic pilot per profile, pending genuine user style approval.
- Large condensed uppercase, cap-height-based leading, intentional photo crop and gestures; warm paper/collage composition, not a mixed palette.
- Actual-image style probe records, hash verification, invalidation and `--phase style` approval. Multi-post batch rendering and non-pilot generation through the CLI are blocked before approval.
- Three additional editorial composition grammars, Anton/Geist tokens with OFL notices, optional approved annotation and relative detail crop. Legacy Barlow tokens remain compatible.
- Source-driven, self-contained editorial landing: interactive artwork stack, native sticky workflow cards, full-image dialog, keyboard/mobile/reduced-motion handling, usable brand Q&A.
- 26 adaptive questions, dedicated style-calibration guidance/template, explicit demo-only labels and no synthetic style/final approval.
- The old nine-post demo is removed from the visual examples; its JSON remains only under tests/fixtures for regression coverage.

Breaking workflow change: old multi-post jobs need a pilot and real style approval before batch verification/export. No automatic migration approval is created. Editorial v2 grammars support portrait 3:4/4:5 only.

## 1.0.0 — 2026-12-08 (historical; visual execution rejected)

- Portable Agent Skills package and Vercel Skills installation workflow.
- Adaptive Indonesian onboarding, multi-brand JSON vault, immutable-through-CLI brand history and pinned job snapshots.
- Brand/brief/direction/copy/visual approvals with dependency invalidation.
- Campaign-only palette overrides, asset provenance and per-brand lookup restrictions.
- Bounded generation ledger with conservative failure accounting, optional OpenAI REST image adapter.
- Four deterministic layouts, exact source typography, raster/SVG/JSON exports and previews.
- Automatic QA plus explicit actual-visual review and user final-approval export gates.
- Offline guide + draft brand JSON builder, fictional 9-post demo, tests, CI configuration, and security/rights notes.

Limitations: provider adapter not live-tested; no hosted auth/database, automatic preference learner, OCR engine, product segmenter, native Figma/PSD/video export, scheduling, analytics, or auto-publishing.
