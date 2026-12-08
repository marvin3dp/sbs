# Publikasi SBS: repository + GitHub Pages

[English](PUBLISHING.en-US.md) · [Bahasa Indonesia](PUBLISHING.id-ID.md) · [Dokumentasi](README.md)

## Tujuan publikasi

- Source: **https://github.com/marvin3dp/sbs**; branch `main`.
- English: **https://marvin3dp.github.io/sbs/**.
- Indonesia: **https://marvin3dp.github.io/sbs/id/**.
- Identitas author: Marvin Edi Pratama. Email commit git bukan alamat kontak website publik.
- Runtime tetap **2.0.0**; landing bilingual **2.4.0**.

Build/commit bukan bukti deployment. Periksa run Actions dan URL publik yang nyata sebelum menyatakan publikasi berhasil.

## Dua keluaran, satu source

```bash
python tools/build_guide.py
python tools/build_site.py
python tools/preview_site.py --port 8000
# Buka http://localhost:8000/sbs/
```

Kompiler memakai standard library Python saja. Aset publik yang sudah disiapkan harus cocok dengan `assets/web/manifest.json`; dependensi generasi hanya untuk maintainer.

| Keluaran | Fungsi |
|---|---|
| `MULAI-DI-SINI.html` | Satu HTML offline dengan default Indonesia, dua katalog tertanam, dan sepuluh poster. URL eksplisit `?lang=en-US` dapat memulai dalam English. Noindex mencegah duplikat portabel dianggap landing bahasa ketiga. |
| `_site/index.html` | HTML English lengkap dan dapat diindeks. |
| `_site/id/index.html` | HTML Indonesia lengkap dan dapat diindeks. |
| `_site/assets/` | Daftar aset lokal eksplisit: poster responsif, tiga WOFF2 beserta lisensi, identitas orisinal, dan social card per bahasa. |
| `_site/sitemap.xml`, `robots.txt`, `404.html` | Dua URL kanonis, petunjuk discovery, serta halaman error bilingual noindex. |
| `_site/build-manifest.json` | Inventaris hash file publik hasil build. |

Hanya `_site/` yang diunggah sebagai artifact Pages. Vault, unggahan, tes, script, credential, dan seluruh source tidak disalin ke artifact itu. `_site/` diabaikan git; HTML mandiri tetap di-commit.

Repository source sendiri adalah distribusi publik: periksa file staged, bukan hanya artifact website. `.gitignore` tidak melindungi secret yang sudah tracked.

## Deployment pertama

1. Autentikasi secara aman di mesin yang akan melakukan push, memakai alur browser GitHub CLI atau SSH/credential dengan scope yang sesuai. **Jangan** menaruh PAT/password/private key di chat, commit, atau URL remote.
2. Periksa kembali remote dan daftar staged. Gunakan repository yang diberikan; jangan membuat repository lain atau force-push menimpa riwayat remote.
3. Push `main` yang sudah direview ke `https://github.com/marvin3dp/sbs.git`.
4. Pada **Settings → Pages → Build and deployment**, pilih **GitHub Actions**. Owner berizin dapat memakai API Pages untuk membuat/mengubah konfigurasi menjadi `build_type: workflow`.
5. Jalankan/pantau **Publish GitHub Pages**. Bila Pages diaktifkan setelah push pertama, jalankan ulang workflow atau dispatch manual.
6. Verifikasi kedua URL bahasa, canonical/hreflang, respons gambar social card, pemuatan font/gambar, dan unduhan offline setelah deployment.

Login browser GitHub CLI resmi dapat meminta scope repository/workflow agar dapat mendorong `.github/workflows/`; tinjau layar persetujuannya. Untuk credential yang dibatasi repository, berikan hanya izin yang diperlukan. Aktivasi Pages mungkin membutuhkan akses owner/admin yang lebih tinggi daripada izin push. Jangan melonggarkan aturan approval/protection hanya agar deployment hijau.

## Pemeriksaan otomatis sebelum deploy

`.github/workflows/pages.yml` memasang tool tes, mengompilasi ulang HTML portabel, menolak drift hasil build, menjalankan regresi Python serta demo pilot fiktif, menguji tiga suite browser, membangun artifact publik, kemudian mengunggah/deploy melalui Actions Pages resmi. Job deploy memiliki `pages:write` dan `id-token:write`; job tes biasa read-only. Tidak ada tahap persetujuan brand klien atau publishing sosial.

`.github/workflows/test.yml` juga memeriksa Python 3.10/3.11/3.12 dan regresi browser pada pull request/run manual. Lockfile npm mem-pin wrapper Playwright opsional.

## SEO dua bahasa, tanpa perilaku tersembunyi

Setiap bahasa memiliki HTML aktual, `<html lang>`, judul, deskripsi, H1, navigasi, FAQ, kontrol, bank pertanyaan, dan deskripsi karya aksesibel sendiri. Kedua halaman menyertakan alternate absolut timbal balik `en-US` / `id-ID` / `x-default`, serta self-canonical URL.

Open Graph/Twitter menggunakan teks lokal dan JPEG **1200×630** yang benar-benar tersedia. JSON-LD menyatakan author, website, proyek source-code, dan halaman bahasa yang nyata. Tidak mengarang rating, pelanggan, harga, testimoni, atau kelayakan rich result.

Pengganti bahasa memakai link normal yang ditingkatkan menjadi pergantian in-place. **Tidak ada** redirect bahasa browser/IP, cookie, browser storage, layanan terjemahan eksternal, atau pengiriman form otomatis. Pergantian satu halaman menjaga isian, pilihan bahasa konten brand yang independen, consent, byte kandidat JSON, panel aktif, agent/mode, serta karya terpilih. Back/Forward mengembalikan bahasa tanpa menginisialisasi ulang form. Galeri dan menu ringkas memiliki pengganti bahasa sendiri di dalam modal native.

Nama brand, flag CLI, HEX, token kode, dan tulisan dalam poster sengaja dipertahankan. Copy antarmuka bahasa natural, deskripsi, dan alt text dilokalkan.

Source gambar responsif 320/640/1080, font WOFF2, preload font selektif, poster utama eager/high-priority yang dapat ditemukan di HTML, serta penundaan gambar penuh tersembunyi mengurangi payload web. Ini **bukan** skor Core Web Vitals terukur atau jaminan ranking/indexing.

### Batasan robots untuk project site

File tersedia pada `/sbs/robots.txt`, tetapi aturan crawler dikendalikan di root origin `/robots.txt`, bukan subpath proyek. Salinan proyek bersifat informatif; ia tidak menimpa kebijakan root `marvin3dp.github.io`. Sitemap tetap tersedia secara mandiri di `/sbs/sitemap.xml`. Verifikasi/pengiriman Search Console, domain kustom, dan konfigurasi root origin membutuhkan akses berizin terpisah; build ini tidak menganggapnya sudah terjadi.

## Mengubah URL deployment

Edit `site/publication.json`, bangun ulang kedua keluaran, lalu perbarui asumsi README/dokumentasi/workflow secara konsisten. Periksa canonical/alternate/social URL absolut, base path aset, link bahasa statis, sitemap, dan mount preview terlindungi. Jangan sekadar mengganti string URL dalam HTML hasil kompilasi.

Server preview lokal hanya membuka path publik hasil build yang eksplisit. Ini preview development—bukan layanan autentikasi production.
