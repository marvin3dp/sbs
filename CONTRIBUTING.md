# Contributing / Berkontribusi

## English

SBS has two independently versioned parts: the **2.0.0 portable skill/runtime** and the **2.4.0 bilingual landing**. A landing change must not silently alter brand schemas, approvals, bundled runtime resources, or original studies.

### Source map

```text
skills/social-brand-studio/   portable skill, CLI, schemas, templates, fonts
site/                        modular HTML/CSS/JS, paired copy catalogs, publication config
tools/build_guide.py          stdlib compiler → self-contained Indonesian-default HTML
tools/build_site.py           stdlib compiler → English / + Indonesian /id/ in _site/
tools/build_public_assets.py  optional, maintainer-only image/font/brand asset generation
assets/                      original SBS branding + reproducible public media
examples/                    fictional fixtures, two pilots, thirty-eight additional studies
tests/                       Python + optional real-browser regressions
docs/                        current bilingual guides + clearly historical design records
```

### Set up and verify

Python 3.10+; Node.js 22.20+ for installer/browser development. Node is not a website or skill runtime dependency.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r skills/social-brand-studio/requirements.txt
.venv/bin/python -m pip install -r tools/requirements-publication.txt
.venv/bin/python tools/build_guide.py
.venv/bin/python tools/build_site.py
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python examples/demo_run.py --vault ./demo-vault
npm ci --ignore-scripts
npx playwright install chromium
npm run test:guide
```

On Windows use `.venv\Scripts\python.exe`. Browser tests need Playwright's supported OS libraries; CI installs them with `npx playwright install --with-deps chromium`. If using an existing Playwright installation, expose it through `NODE_PATH` and the required native-library path rather than committing dependencies.

The optional development wrapper commits an npm lockfile for Playwright and its dependencies. Use `npm ci --ignore-scripts` for a clean, pinned installation; browser binaries are installed explicitly.

### Rebuild media only when needed

```bash
.venv/bin/python tools/build_public_assets.py
.venv/bin/python tools/build_guide.py
.venv/bin/python tools/build_site.py
```

This derives thumbnails, WOFF2 fonts, outlined SVG branding, README covers, contact sheet, and social cards from bundled sources. It does **not** request new photos or touch a brand vault. `assets/web/manifest.json` records output and source hashes. Reproduction assumes the same renderer/font-library versions; Pages uses the reviewed, hash-checked committed media and needs only Python's standard library to compile.

The separate `tools/build_landing_studies.py` recreates the thirty-eight landing study poster compositions across eight visual families from the existing photos. Do not run it as an incidental copy/SEO change. Never overwrite the two original pilots or private uploaded references.

### Copy and locale changes

- Edit paired `site/locales/en-US.json` and `site/locales/id-ID.json`; keep all message keys and 26 real question IDs in parity with `site/copy-manifest.json`.
- Use existing `data-i18n-*` hooks and inline-safe copy. Do not insert scripts, event attributes, arbitrary markup, or remote requests into catalogs.
- English has the static root URL; Indonesian has `/id/`. No browser-language redirect, cookie, or storage-based preference.
- Language changes are presentation only: preserve user values, brand content language, consents, candidate bytes, panel, agent/mode, and selected artwork. A route/language/agent change grants no approval.
- Preserve dialog focus/Escape, swipe-vs-scroll intent, reduced motion, exact study palettes, centered icons, and the particle wordmark.
- Rebuild `MULAI-DI-SINI.html`; commit the generated portable HTML, but **not** `_site/` or test artifacts. Check the Pages artifact and both languages in a real browser.

### Safety and review

Keep secrets, vaults, client assets, uploads, and generated private outputs out of git; `.gitignore` does not remove already tracked files. Inspect the staged file list. Do not bypass approval or fabricate test/visual-review results. Test success is technical evidence, not aesthetic approval. Submit public, synthetic reproductions instead of confidential client material.

## Bahasa Indonesia

SBS terdiri dari **skill/runtime portabel 2.0.0** dan **landing bilingual 2.4.0** yang versinya terpisah. Perubahan landing tidak boleh diam-diam mengubah schema brand, approval, resource runtime, atau studi asli.

Gunakan langkah setup/tes di atas. Windows memakai `.venv\Scripts\python.exe`. Wrapper development opsional ini menyertakan lockfile npm; gunakan `npm ci --ignore-scripts` untuk instalasi bersih dengan dependensi yang dipin. Binary browser dipasang secara eksplisit.

- Copy berada di dua katalog `site/locales/`; jaga kesetaraan key dan 26 ID pertanyaan asli.
- English memakai root statis, Indonesia `/id/`. Tidak ada redirect bahasa browser, cookie, atau penyimpanan preferensi.
- Pergantian bahasa hanya mengubah presentasi: isian, bahasa konten brand, consent, byte kandidat, panel, agent/mode, dan karya aktif harus tetap utuh.
- Bangun ulang HTML portabel dan situs; commit `MULAI-DI-SINI.html`, bukan `_site/` atau artifact tes.
- Generator media opsional hanya menurunkan aset dari source yang sudah ada, bukan membuat foto baru atau menulis vault. Gunakan versi library yang sama bila membutuhkan hash identik; Pages memverifikasi aset hasil review yang sudah di-commit.
- Jaga fokus/Escape modal, intent swipe/scroll, reduced motion, palet studi, ikon terpusat, dan wordmark partikel.
- Jangan memasukkan secret, vault, aset klien, unggahan privat, atau hasil klien ke git. Tinjau daftar staged; `.gitignore` tidak menghapus file yang sudah tracked.
- Jangan mengarang hasil tes atau melewati approval. Lulus tes bukan persetujuan estetika. Contoh bug harus sintetis dan aman dipublikasikan.

[Documentation / Dokumentasi](docs/README.md) · [Publishing / Publikasi](docs/PUBLISHING.en-US.md)
