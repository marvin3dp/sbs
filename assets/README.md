# SBS public assets / Aset publik SBS

## English

Original SBS branding uses a condensed **SBS** wordmark inside printer's-registration corners: a small visual contract between creative work and deliberate production. Paper/ink form the neutral studio identity; lime is a controlled accent. The Warm–Editorial studies retain their own paper/vermilion palette rather than being recolored to match the studio.

| Folder | Purpose |
|---|---|
| `brand/` | Original outlined SVG lockups for light/dark backgrounds; high-contrast favicon. No remote fonts/scripts. |
| `readme/` | English/Indonesian, light/dark README covers; the forty-study, eight-family contact sheet. |
| `social/` | Localized 1200×630 social preview JPEGs, not remote stock placeholders. |
| `web/prints/` | 320/640px derivatives of the forty unchanged 1080×1440 posters across eight visual families. |
| `web/fonts/` | WOFF2 format conversions of the bundled Anton, Geist, and Instrument Serif fonts. Glyphs/family names are preserved. |
| `web/manifest.json` | SHA-256 output/source provenance for the generated publication assets. |

Reproduce with `python tools/build_public_assets.py` after installing `tools/requirements-publication.txt`; see [Contributing](../CONTRIBUTING.md). JPEG/font byte identity depends on the same tool versions. No network call, new photo generation, client upload, vault write, or approval is performed by this script.

The README covers are original local compositions of existing fictional REKA posters; they are not photographs of printed campaigns or client work. Source photos are AI-generated fictional adults. The original reference uploads are not distributed. See [NOTICE.md](../NOTICE.md) and `examples/landing-studies/photo-provenance.json`.

Original code/design composition follows the repository's MIT terms; font files retain the corresponding SIL OFL licenses in `skills/social-brand-studio/assets/fonts/`. The web compiler distributes the three relevant font notices beside WOFF2 files and inside the portable HTML. Outlined logo artwork does not convert the font software itself to MIT. There is no trademark-clearance or exclusive-rights promise.

## Bahasa Indonesia

Identitas SBS yang orisinal memakai wordmark **SBS** condensed di dalam sudut register cetak: kontrak visual kecil antara kreativitas dan produksi yang disengaja. Kertas/tinta menjadi identitas studio netral; lime dipakai sebagai aksen terkontrol. Studi Warm–Editorial mempertahankan palet kertas/vermilionnya sendiri, bukan diwarnai ulang mengikuti studio.

`brand/` berisi lockup SVG light/dark dan favicon. `readme/` memuat sampul EN/ID untuk dua tema serta contact sheet empat puluh studi dalam delapan keluarga visual. `social/` berisi preview sosial lokal 1200×630. `web/` berisi turunan poster, font WOFF2, serta manifest hash.

Aset direproduksi dari source yang sudah ada melalui generator lokal; tidak ada permintaan jaringan, foto baru, upload klien, penulisan vault, atau approval. Hash identik memerlukan versi tool yang sama. Sampul merupakan komposisi lokal poster konsep REKA fiktif, bukan dokumentasi campaign cetak atau klien nyata. Foto bersumber dari generasi AI; unggahan referensi asli tidak dibundel.

Kode/desain komposisi orisinal mengikuti MIT repositori; software font tetap memakai SIL OFL masing-masing. Konversi WOFF2 menjaga glyph dan nama family; lisensi font ikut didistribusikan. Tidak ada janji clearance merek, hak eksklusif, atau kelayakan komersial universal. Rincian: [NOTICE.md](../NOTICE.md).
