# 07 · Format, export, dan batas publishing

Diperiksa 8 Desember 2026. Spesifikasi platform dapat berubah; cek lagi jika metode upload, akun, atau scheduler berbeda.

## Preset runtime

| Key | Export | Penggunaan |
|---|---|---|
| portrait-4x5 | 1080×1350 | Default konservatif untuk feed/campaign; konfirmasi publisher |
| portrait-3x4 | 1080×1440 | Foto portrait yang lebih tinggi; runtime membatasi pada upload manual |
| square | 1080×1080 | Post square/generic social |
| story-9x16 | 1080×1920 | Static story; bukan video/Reels |

Instagram Help Center menyebut foto lebar 320–1080px dipertahankan pada rentang rasio 1.91:1 hingga 3:4, dengan batas tinggi 1440px pada lebar 1080px. Karena itu 4:5 bukan satu-satunya format foto portrait yang didukung. Sumber: [1](https://help.instagram.com/1631821640426723/?helpref=related_articles).

Namun dukungan aplikasi manual, Graph API, scheduler, carousel, dan tampilan crop tidak boleh dianggap identik. Runtime menolak preset 3:4 dengan `api|scheduler` sebagai **guard konservatif implementasi**, bukan klaim bahwa semua API selamanya menolak 3:4. Bila perlu ukuran baru, verifikasi dokumentasi connector/versi API lalu adaptasi schema/renderer dan test.

## Crop dan safe area

- File export utuh adalah sumber final; grid preview hanyalah perkiraan center crop 3:4.
- Margin teks utama baseline runtime sekitar 64px horizontal. Bounds check feed menggunakan batas internal 54px horizontal dan 50px vertikal.
- Story memakai content top 260px/bottom 310px dan bounds check konservatif 220/280px untuk teks. Ini **bukan safe area resmi universal**; UI, sticker, tombol, iklan, dan penempatan dapat berbeda.
- Preview 360px memudahkan review mobile; tidak meniru semua layar/perangkat.
- Crop foto memakai focal point manual `[x,y]` dalam 0..1; tidak ada face detector/subject segmentation otomatis.
- Jangan membangun pesan yang bergantung pada sambungan puzzle grid. Tiap post harus tetap utuh maknanya.

Untuk carousel, jaga dimensi konsisten dalam satu job dan rancang urutan slide. Untuk feed-series, `p01..pNN` adalah urutan desain; sepakati urutan publikasi aktual dan pengaruh pinned posts terpisah.

## Paket hasil

- `pNN.png`: RGB master dengan sRGB profile.
- `pNN.jpg`: JPEG sRGB quality 94; ukuran file tergantung foto.
- `pNN.svg`: embedded assets/fonts, teks editable. Efek foto/gradient adalah layer raster, bukan semua vector.
- `pNN.layout.json`: posisi, font hash, warna, sumber teks, asset metadata, dan operations.
- `contact-sheet.jpg`: overview utuh.
- `grid-preview.jpg`: simulasi crop perkiraan.
- `phone-preview.jpg`: contoh p01 lebar 360px; reviewer bisa membuat preview tambahan untuk post lain.
- `manifest.json`: hash dan automatic checks.
- Setelah final export: `captions.md`, `production-snapshot.json`, `delivery-manifest.json`, ZIP.

Beberapa editor mengabaikan embedded fonts SVG. Instal font yang lisensinya sesuai jika perlu, dan cek perbedaan render. Runtime ini tidak menghasilkan PSD, Figma native, video, scheduler-ready media URLs, atau analytics dashboard.

Arsip produksi memuat metadata bisnis/internal dan notes hak pakai. Jangan unggah seluruh ZIP/vault ke media sosial atau hosting publik. Untuk client handoff, tinjau juga apakah lisensi stock/font mengizinkan editable-source redistribution; jika tidak, serahkan raster final sesuai lisensi dan batasi sumber editnya.

## Publishing: di luar runtime ini

Dokumentasi Meta Content Publishing yang diperiksa menyatakan kebutuhan akun professional, login/permission yang sesuai, media yang bisa diakses server Meta, serta batasan format JPEG untuk image publishing melalui API tersebut. Persyaratan login/permission bervariasi menurut flow; jangan mengasumsikan semua flow harus persis sama. Sumber: https://developers.facebook.com/docs/instagram-platform/content-publishing/

Jika kelak menambah publishing:
1. Verifikasi tipe akun, auth flow, permission/app review, API version, ukuran/format, dan rate limit saat itu.
2. Minta izin khusus untuk mengunggah media ke host publik atau URL yang dapat diakses Meta.
3. Gunakan OAuth/secret manager, bukan token dalam profile brand.
4. Buat draft/schedule preview dengan tanggal dan timezone yang dikonfirmasi.
5. Minta persetujuan publikasi terpisah, gunakan idempotency/duplicate protection dan status polling terkontrol.
6. Catat container/media ID dan hasil actual publish. Tidak menyatakan “sudah terposting” dari sekadar request create container.

Tidak satu pun langkah publish di atas diimplementasikan atau diklaim sudah diuji dalam paket ini.
