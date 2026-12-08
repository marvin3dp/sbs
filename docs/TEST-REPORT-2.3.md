> Historical landing 2.3 record, retained unchanged in scope. For current verification see [TEST-REPORT.md](TEST-REPORT.md).

# Verification report · runtime 2.0.0 / landing 2.3

**Observed on 2026-12-08 (UTC).** Local checks are not aesthetic approval, rights clearance, paid-provider access, proprietary-agent benchmarks or formal accessibility certification.

## Scope and actual state

The current revision redesigns **desktop navigation and the mobile/tablet menu**, and adds **eight new photographs + eight complete posters**. Two original pilots are preserved: **10 works total, five per family**, all reachable in the hero and section 01 popup. The original SBS interface concept is **Studio Index → Study Room**, based on research rather than copied artwork/components.

**No actual user aesthetic approval exists.** These eight additional landing studies were explicitly requested, not an authorized client feed. No brand-vault writes, style/final approval, final campaign export, paid-provider adapter test or remote/social publication occurred. The native host image tool was actually used for eight new photographic layers; it is not mislabeled a mock or a paid external API test.

## Current source checks actually observed

| Check | Result |
|---|---|
| Python suite | **91 passed**, zero failures, **15.448s**: 62 runtime + 15 original build + 14 archive/artwork regressions |
| JavaScript | Syntax checks passed for form, archive, site/dispatch and particle modules |
| General browser suite | **120 named assertion categories**, Playwright 1.65.2 / Chromium |
| Archive/navigation browser suite | **199 named assertion categories**; raw results linked below |
| Responsive widths | Combined **320, 360, 390, 600, 768, 850, 1024, 1100, 1101, 1280, 1440, 1920, 2560px**; zero document/index horizontal overflow |
| Breakpoint | Native tablet/phone index at ≤1100px; five-column navigation at 1101px and wider |
| Menu behavior | All five destinations, real modality, forward/reverse focus containment, Escape, focus return, destination-heading focus, reversible scroll lock and compact→desktop resize passed |
| Hero coverage | Every one of the ten distinct IDs reached with next controls; actual image bytes match; exact wrap after ten; same-family rear cards; family memory; keyboard/Home/End and roving thumbnails passed |
| Enlargements | Every print-register entry opens its own actual, unfiltered 1080×1440 poster, title, status and correct family palette; close restores focus to its print |
| Popup controls | All ten reached with next controls; next retains focus; family controls and roving thumbnails work; backdrop, Escape and Tab/Shift+Tab passed |
| Native touch input | Chromium CDP touch events actually move the hero and popup; swipes do not accidentally enlarge; the next menu/close tap is not eaten; vertical movement scrolls the page without changing artwork |
| Motion | No autoplay; reduced-motion archive remains usable and disables transitions |
| Main icon geometry | **19 geometry sets**, maximum box/painted-path center error **0 CSS px**, including modal X and new prev/next controls |
| Index icon geometry | Eight compact-width checks cover menu X and the header index glyph; each within **0.6 CSS px** |
| Form/dispatch regressions | Three real tab panels; live proof, literal text safety, five HEX/contrast/explicit consents, contextual editing, stale JSON/handoff invalidation, 4 targets/3 modes, correct flags, actual copy payloads and clipboard fallback all retained |
| Questions | All **26** questions and all three scopes retained; expanded drawers/panels/dispatch modes fit the regression widths |
| Particles | **5,995 sampled points**, cap 6,200; real bitmap scatter, pixel-exact reformation, idle/offscreen pause, keyboard/touch, DPR≤2, reduced-motion and missing Canvas/metrics fallbacks passed |
| Opaque-origin viewer | Both native dialogs, the new works, all-ten navigation, particles, proof, agent selector and manual clipboard fallback work in `sandbox="allow-scripts"` |
| External requests/errors | **0 external HTTP(S) requests and 0 page errors in each browser suite** |
| Artwork files | Eight distinct 1024×1024 photographs, eight 1080×1440 PNG/JPEG posters with fixed sRGB, editable standalone SVGs, actual source text and crop bounds validated |
| Headline sampling | New poster headline 5th-percentile sampled glyph/background contrast ≥3:1. This is measured source-composition evidence, not raster OCR or blanket contrast certification |
| Asset integrity | Manifest IDs/order/count/path/approval/hash checks; malformed paths, duplicates, missing IDs, relabelled approval and changed asset bytes are rejected |
| Single embedding | Each of the ten poster JPEG payloads occurs **once** in HTML, shared by every view |
| Reproducibility | HTML compiler byte-reproducible; all 32 new poster export/layout files plus the manifest byte-identical on compositor rerun |
| Preservation | All **52** portable skill resources, both original pilot JPEGs, form HTML/JS, desk CSS, dispatch implementation and particle JS byte-identical to delivered UI 2.2 |
| Skill validator | Source skill validates again after the UI revision |
| Protected preview | Serves exact current **4,798,174-byte** HTML; `/.git/config`, `/brand-vault/`, `/site/archive.js` and `/examples/landing-studies/manifest.json` return 404 |

Raw evidence:

- [browser-test-results-2.3.json](browser-test-results-2.3.json): general regression suite, **120 categories**.
- [archive-browser-test-results-2.3.json](archive-browser-test-results-2.3.json): navigation/archive suite, **199 categories**.
- [test-results-2.3.json](test-results-2.3.json): combined current source checks and separately labeled prior install/runtime observations.
- [LANDING-2.3.md](LANDING-2.3.md): inspected sources, access limits, original decisions and artwork inventory.

Actual photographs, four-up internal poster reviews, desktop/phone header and hero, tablet/phone index, enlarged works, a standalone SVG and the gallery were opened for visual inspection. Screenshots are developer evidence, not a substitute for user acceptance. Private reference screenshots/clips and test artifacts are not release assets.

## Build/runtime boundary

The standard-library HTML builder uses the prepared images; it neither generates new images nor imports runtime approval state. `build_landing_studies.py` is a separate, explicitly unapproved landing compositor using included photographs; it does not open or write a brand vault. The 62 unchanged runtime tests continue to exercise isolated brands, snapshots, approvals, asset provenance, budgets, mock provider contracts, rendering, QA, export and style gates.

Multi-post runtime production/non-pilot generation still requires an actual matching style approval. Re-rendering/tampering/relevant input edits invalidate it; unrelated post assets preserve an unchanged pilot. Synthetic test actors are not user approval. Five landing studies per family demonstrate variations, **not an approved feed rhythm or commercial campaign**.

## Historical installation observations, not new proprietary-agent tests

- Vercel Skills CLI **1.10.1** previously discovered and copied the skill for Claude Code/Codex/Cursor.
- A copied runtime doctor and synthetic pilot with **26 checks** passed; full batch was blocked without style approval.
- Original Bold/Warm pilots previously passed **26/29** technical checks and remain unapproved.
- UI 2.1 only corrected portable NOTICE wording relative to original v2. UI 2.2 and **UI 2.3 change none of those 52 portable files**.

The installer does not grant image models, credentials, tools, licensing or API budget. Those observations are not rebranded as new tests of every proprietary agent/model.

## Environment and limits

Python 3.11.18; Linux x86_64; Node 22.23.5; npm 10.9.9; Pillow 12.3.0; fonttools 4.69.1; jsonschema 4.26.0. Browser: headless Chromium with emulated touch, not physical-device Safari/Firefox/WebKit testing.

- No formal WCAG, security, aesthetic or all-browser certification.
- SVG retains text/fonts/photo layers, but native Figma/PSD/video export is not implemented and app rendering can vary.
- Exact flat palette tokens do not mean photographic JPEG pixels contain only three colors.
- Native photo outputs are **1024×1024**, not falsely described as native 1080×1440; poster crop/resampling preserves aspect.
- POSIX multiline install commands need the documented one-line conversion in PowerShell/CMD. Windows execution was not added to this revision.
- No live paid-provider adapter test, authenticated approval, automatic memory retention, remote GitHub publication or social publishing.
- Clipboard/download restrictions vary by viewer; visible JSON/command text and local-browser opening remain fallbacks.

Code/fonts retain MIT/OFL notices. User uploads and third-party research media/code are not bundled.
