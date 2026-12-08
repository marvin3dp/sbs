# Revisi visual · Edition 02 / landing 2.3

Diperiksa pada **8 Desember 2026**. Status desain: dua pilot aktual dan delapan studi landing tambahan tersedia; **belum ada persetujuan estetika pengguna**. Dokumen ini menjelaskan keputusan, bukan menyatakan output sudah pasti cocok.

## Revisi terbaru: Studio Index → Study Room

Landing 2.3 mendesain ulang navbar desktop dan menu mobile/tablet, lalu memperluas arsip menjadi **10 karya / 5 per keluarga**. Empat foto baru dan empat poster dengan komposisi berbeda dibuat untuk masing-masing arah, sebagai studi landing yang diminta secara eksplisit—bukan approval produksi brand. Hero manual, pemilih keluarga, lima thumbnail per file, print register dan popup membuat semuanya dapat dicapai tanpa autoplay atau mencampur visual families.

Riset meliputi diagram Isaac León (2022–24), frame menu/gallery Quentin Hocdé (2026), perbandingan index/menu lama, artikel Savvi/Levrant (2026) dan WAI-ARIA APG. Tanggal, apa yang benar-benar dilihat vs hanya dibaca, alasan 3D/infinite tidak dipakai dan delapan komposisi original dicatat di [LANDING-2.3.md](LANDING-2.3.md). Tidak ada artwork, code atau media referensi yang dibundel.

### Yang dipertahankan dari 2.2: section 03–04

Landing 2.2 mengubah seluruh form/install menjadi **Brand File → Studio Dispatch**: indeks berkas, proof identitas yang mengikuti isian, lembar token dan izin, drawer JSON, conversation index, label pengiriman skill dan pemilihan agent yang benar-benar mengganti command. Ini rancangan khusus fungsi SBS, bukan penyalinan bentuk situs riset. Ringkasan yang dapat diedit tidak menganggap profil sudah approved, dan tahap instalasi tidak mengaku sudah dijalankan.

Riset terbaru mencakup OMOS/Studio Unthink (2026), Camber (2025), screenshot brief MARKÉTIKA/REBOOT yang benar (2022/2023), serta prinsip check-answers GOV.UK. Apa yang dilihat/dibaca, batas akses gambar, apa yang diterapkan dan apa yang sengaja ditolak dicatat rinci di [LANDING-2.2.md](LANDING-2.2.md). Tidak ada screenshot, logo, font tambahan atau kode mereka di dalam deliverable. Pada 2.2 galeri, kedua pilot dan partikel tidak diubah. Di 2.3 arsip galeri diperluas, sedangkan pilot, form/desk/dispatch dan partikel tetap dipertahankan.

## Masalah v1 yang diakui

V1 secara teknis dapat dirender/diinstal, tetapi visualnya ditolak: headline lemah, layout berulang, tiga foto dipakai berulang, banyak ruang kosong tanpa fungsi, dan dua keluarga referensi menjadi palet kompromi. Unit tests tidak menilai hal-hal itu. Karena itu revisi tidak cukup dengan mengganti copy landing atau menambah kartu fitur.

## Riset yang dipakai

| Sumber | Temuan yang relevan | Keputusan pada proyek ini |
|---|---|---|
| Webflow, *8 web design trends to watch in 2026* | Ownable visual systems, human craft, radical brevity; diferensiasi bukan sekadar efek yang mudah diulang | Satu hero typography-led, karya asli sebagai fokus, copy lebih pendek, tidak memakai feature-card grid sebagai identitas utama. [1](https://webflow.com/blog/web-design-trends-2026) |
| Adobe Express, *Top 10 graphic design trends for 2026* | Exaggerated typography, organic imperfection, editorial freeform, collage/layered visuals | Condensed uppercase dengan bobot nyata; profile warm mempunyai lapisan foto/kertas dan anotasi, bukan versi neon yang diganti krem. [4](https://www.adobe.com/express/learn/blog/design-trends-2026) |
| Awwwards / Hear, *Card stacking through scroll* | Contoh konkret card stack sebagai interaksi/urutan cerita | Hero stack kini menelusuri sepuluh karya dalam dua keluarga; workflow memakai native sticky stack. Tidak menyalin artwork, UI, kode atau scroll behavior situs tersebut. [2](https://www.awwwards.com/inspiration/card-stacking-through-scroll-hear) |

Webflow/Adobe adalah forecast **untuk 2026**; itu bukan pernyataan semua artikelnya pertama dipublikasikan di 2026. Card stacking juga bukan pola yang baru ditemukan tahun ini. Riset dipilih berdasarkan relevansi terhadap referensi pengguna, bukan karena semua tren harus ditempelkan.

## Pisahkan tiga identitas

1. **Identitas produk/landing:** paper netral, ink, Anton + Instrument Serif + Geist; karya berwarna menjadi protagonis. Tidak menetapkan palette untuk pengguna.
2. **Profil A — Bold / Neon:** sinematik gelap, headline condensed uppercase rapat, lime gesture besar; studi landing 2.3 memakai ink/lime/paper, tanpa menampilkan pink/violet yang tidak digunakan sebagai warna poster.
3. **Profil B — Warm / Editorial:** paper/ink/vermilion, type labels dominan, manusia/proses/material, overlap foto dan anotasi analog.

Nama/logos/copy/identitas orang pada referensi tidak ditransfer. Warna demo hanya kandidat studi; primary brand berikutnya tetap perlu Q&A dan konfirmasi sendiri.

## Yang benar-benar dibuat

### Pilot A

- Foto baru: orang dewasa fiktif, cahaya keras, interior mobil gelap, focal point di kanan.
- Headline empat baris uppercase dengan Anton, leading berdasar cap-height; tidak diperkecil menjadi body text.
- Gesture lime berskala besar menghubungkan sisi kiri/bawah ke kanan, menghindari wajah dan kata utama.
- Gradient proteksi teks, bukan kotak gelap kasar di atas seluruh foto.

### Pilot B

- Foto baru: orang dewasa fiktif bekerja di studio; main photo dan satu detail crop yang dipilih dari foto tersebut.
- Kertas netral, label hitam untuk tiga baris headline, annotation pendek yang tercatat dalam copy fixture.
- Framing miring dan overlap kecil membentuk kedalaman analog; bukan efek glow/3D generik.
- Caption dan footer ditempatkan di area terbaca, bukan di atas foto gelap tanpa proteksi.

**Batas evaluasi:** runtime tetap satu pilot per profil. Lima studi landing per keluarga kini menunjukkan variasi foto/komposisi, tetapi ritme feed klien 9-post dan approval produksi tidak diklaim. Typographic source checks bukan independent raster OCR. Style/final approval belum diberikan pengguna.

## Landing sebagai antarmuka, bukan presentasi statis

- Hero **card stack** dapat dipindahkan dengan klik, tombol panah, keyboard kiri/kanan atau swipe horizontal; scroll vertikal tetap native.
- Hero kini menelusuri sepuluh karya aktual: dua pilot + delapan studi tambahan. Rear cards tetap satu keluarga; cover pink dekoratif tidak dipakai; board/popup menampilkan tiga token keluarga yang sesuai.
- Dua profile boards menjadi editorial light-table: poster besar, posisi asimetris, ghost type dekoratif, annotation, HEX swatches dan preview besar. Tombol memilih arah **tidak** mengisi warna atau consent memory.
- Semua ikon UI adalah SVG yang berbagi viewBox 24; X popup simetris dan note hero memakai asterisk delapan arah sesuai koreksi pengguna. Pusat geometri path diuji, bukan sekadar baseline karakter font.
- Footer lime menampilkan SBS berukuran besar. Titik benar-benar disampling dari bentuk huruf, terpecah saat hover/tap/keyboard dan menyatu kembali. Canvas berhenti setelah settle/di luar layar; fallback DOM untuk reduced motion/Canvas yang tidak tersedia. Riset dan implementasi asli: [LANDING-2.1.md](LANDING-2.1.md).
- Workflow memakai sticky stack untuk mengomunikasikan urutan keputusan. `prefers-reduced-motion` mengembalikannya ke document flow biasa.
- Brand builder tiga langkah kini berbentuk dossier dengan live proof dan drawer JSON; tetap fungsional: HEX eksplisit, kontras, persetujuan warna/font/memory, JSON draft, invalidation saat diedit, copy/download fallback.
- HTML memuat font, foto, CSS dan JavaScript lokal tersemat; tidak bergantung pada CDN, GSAP, backend atau request jaringan.
- Mobile/keyboard/preview dialog diuji. Saat review ditemukan clipping judul mobile akibat konflik nama font `Serif` dengan generic CSS; alias diganti menjadi `EditorialSerif`, lalu bounds teks aktual diuji ulang. Sekadar menyembunyikan overflow tidak dianggap perbaikan.

## Perubahan ke skill, bukan hanya demo

- Dua file profile grammar + preview nyata ikut paket skill terpasang.
- Tiga composition grammars baru, token font baru, annotation sebagai approved copy, dan detail crop relatif; bukan crop piksel tetap untuk semua foto.
- State `STYLE_PROBE_READY / STYLE_PROBE_NEEDS_FIX / STYLE_APPROVED` dan fingerprint pilot.
- Render batch count>1 dan generasi non-pilot melalui CLI memerlukan style approval. Hash/file/input berubah membatalkannya.
- Native tool di luar CLI tidak bisa dikendalikan software ini. Instruksi agent, review manusia, budget dan consent tetap wajib; tidak ada klaim sandbox/authenticator.
- Tidak ada migration auto-approve dari contoh lama. Penerimaan desain harus berasal dari gambar aktual yang dilihat pengguna.

## Yang sengaja tidak dipakai

Gradient blobs, glow berlebihan, ikon sparkle generik, marquee otomatis, statistik palsu, logo klien palsu, scroll-jacking, banyak feature panels setara tanpa hirarki, dan label “premium” sebagai pengganti keputusan art direction. Konsistensi tidak berarti satu template diulang.

Screenshot/clip/kode milik sumber riset dan referensi unggahan asli tidak didistribusikan. Baca `NOTICE.md` untuk lisensi dan provenance.
