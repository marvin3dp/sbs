# REKA · 60 unapproved landing studies / 12 visual families

**12 visual families × 5 works each (60 works total).** Two preserved runtime pilots (`bold-01`, `warm-01`) plus **58 landing studies** across `Bold / Neon`, `Warm / Editorial`, `Urban / Emerald`, `Kinetic / Run`, `Studio / Ad`, `Swiss / System`, `Atelier / Plum`, `Riso / Lilac`, `Quiet / Luxe`, `Organic / Form`, `Y2K / Digital Pop`, and `Bauhaus / Mod` — each built with its own 1024×1024 photo and full 1080×1440 composition.

Ini arsip studi untuk landing, **bukan feed brand yang sudah disetujui**. Tidak ada style/final approval atau write ke brand vault. REKA dan semua figur dewasa pada foto bersifat fiktif/AI-generated; bukan portofolio atau commissioned shoot.

## Di mana filenya?

- `photos/`: **58 JPEG sumber foto, 1024×1024**, RGB dengan profil sRGB. Foto utuh, bukan crop poster. SHA-256 dan asal gambar dicatat di `photo-provenance.json`.
- `posters/`: **58 desain lengkap 1080×1440 (3:4)**, masing-masing `.png`, `.jpg`, `.svg`, `.layout.json`.
- `manifest.json`: **60 karya** (`version: 2.8.0`) beserta ID, judul, alt text, art direction, path, hashes, jenis karya dan `approved:false`.
- `photo-provenance.json`: catatan sumber 58 foto, dimensi aktual dan hashes. Nama model generator yang tidak diekspos tool tidak dikarang.
- Dua pilot lama tetap di `../calibration/bold-neon/p01.*` dan `../calibration/warm-editorial/p01.*`, **tidak** diduplikasi/ditimpa menjadi post runtime p02–p05.

| Berkas baru | Judul | Arahan foto dan komposisi |
|---|---|---|
| `bold-02.*` | Bukan main aman. | Potret hard-flash di pagar metal; manifesto kiri dan gestur lime bawah |
| `bold-03.*` | Ideas, made real. | Kertas lime/klip di meja beton; lime field, serif italic dan photo window |
| `bold-04.*` | Make your move. | Figur pada tangga beton; split field, arrow, type panel dan architectural crop |
| `bold-05.*` | Stay curious. | Figur membawa kamera di jalan malam; street frame dan typographic coda |
| `warm-02.*` | Ide punya cerita. | Potret berkacamata dalam studio hangat; cream type dan listening note |
| `warm-03.*` | Ruang untuk ide. | Lampu merah, buku kosong, kopi; field-note collage, label, detail crop dan asterisk |
| `warm-04.*` | Orang dulu. Baru idenya. | Dua rekan berdiskusi; bingkai lapang dan headline bawah dengan penekanan analog |
| `warm-05.*` | Detail punya arti. | Kursi kulit/krom, cahaya sore; cover vermilion, material window dan type contrast |

Arahan di tabel adalah **ringkasan art direction**, bukan janji prompt/seed dapat menghasilkan foto identik. Referensi unggahan dipakai sebagai mood fotografi, tidak untuk menyalin orang, logo, teks atau grid. Tidak ada gambar situs riset yang dimasukkan ke poster.

## Format, QA dan editability

Poster disusun lokal dengan font OFL yang sudah ada: Anton, Barlow/Barlow Condensed dan Instrument Serif. Crop mempertahankan proporsi sumber. `.layout.json` mencatat ink bounds, ukuran/typeface, crop, hash foto dan sampling kontras di lokasi glyph; ini **bukan OCR, bukti legal atau approval manusia**.

SVG menyimpan `<text>` editable dan font embedded, satu photographic image embedded dan clip/use untuk crop. File tetap mandiri saat dibuka lokal; aplikasi desain yang tidak mendukung embedded fonts/SVG secara penuh dapat mengubah rendering. Tidak ada janji Figma/PSD native.

```bash
# Dari root paket; Pillow diperlukan, tidak membutuhkan API key/network.
python tools/build_landing_studies.py
python tools/build_guide.py
```

Compositor ini hanya membangun ulang asset studi yang sudah diizinkan, **bukan perintah produksi runtime**. Ia tidak memanggil generator baru, tidak mengimpor `sbs`, tidak memberi approval, dan tidak membuka vault. Untuk brand pengguna, kembali ke Q&A, primary HEX, consent, satu pilot aktual dan approval yang benar-benar diberikan.

Lihat [konsep dan riset](../../docs/LANDING-2.3.md), [provenance/lisensi](../../NOTICE.md), serta [laporan QA](../../docs/TEST-REPORT.md). Foto AI tidak memberi jaminan hak eksklusif, likeness/trademark clearance atau kelayakan komersial universal.
