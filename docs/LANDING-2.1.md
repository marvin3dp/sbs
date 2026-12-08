# Landing rebuild 2.1 · 8 Desember 2026

Scope: **reset desain `MULAI-DI-SINI.html`**, bukan produksi feed baru atau perubahan approval. Skill/runtime tetap **2.0.0**. Kedua pilot REKA tetap belum disetujui pengguna; gambar JPEG-nya tidak diubah.

## Permintaan yang ditangani

- Ikon yang tidak center, khususnya tombol tutup popup.
- Mengganti panah pada “Bukan satu template untuk semua brand.” dengan asterisk delapan arah seperti **✳**.
- Menata ulang `01 / THE VISUAL LANGUAGE` agar lebih mencolok; warna sesuai poster masing-masing.
- Memperbarui keseluruhan landing, bukan menumpuk patch dekoratif.
- Footer berisi **SBS berukuran besar**, pecah menjadi partikel saat hover dan menyatu kembali.

## Arah: an editorial light table

Halaman ditulis ulang dari source: wordmark SBS, masthead dua baris dengan outline type, hanya dua poster aktual di hero, orbit lime, galeri asimetris, proses gelap dengan sticky cards, form yang lebih terbaca, panel instalasi baru, colophon ringkas, dan footer lime penuh.

Dua karya tidak lagi diletakkan sebagai thumbnail di samping tumpukan body copy. Board A lebih lebar; board B turun dari baseline-nya. Poster menjadi pusat komposisi, dengan framing miring, judul berukuran besar, annotation editorial dan akses zoom. Di mobile, urutannya kembali satu kolom. Ghost type dekoratif boleh terpotong; **poster aktual, heading bermakna, dan ikon tidak disembunyikan dengan document overflow**.

### Token warna yang benar

| Board | Ground | Ink/paper | Accent |
|---|---|---|---|
| Bold / Neon | `#10110F` | `#F3F2E7` | `#D8FF3E` |
| Warm / Editorial | `#EFEADB` | `#11110F` | `#B92A1E` |

Builder membaca nilai tersebut dari fixture profil yang dipakai pilot. CSS board, swatch berlabel HEX, dan palet popup memakai sumber yang sama. **Pink/violet yang tidak muncul pada pilot Bold tidak lagi ditampilkan sebagai warna pilot.** Foto dan JPEG tidak diberi filter CSS atau recolor.

Ini token demo, **bukan primary brand pengguna**. Memilih rute tetap tidak mengisi warna brand, tidak memberi consent memory dan tidak mencatat approval.

## Ikon: bukan alignment karakter font

Ikon panah, copy, menu, plus, star dan close adalah SVG inline dengan `viewBox="0 0 24 24"`. Tombol ikon memakai `display:grid; place-items:center; padding:0; line-height:0`. X simetris digambar sebagai dua path, bukan karakter `×` dengan metrik baseline yang bergantung pada font.

Tes browser membandingkan **pusat kotak SVG dan pusat geometri path** dengan pusat tombol. Copy feedback hanya mengganti label; SVG tidak hilang setelah tombol Salin dipakai.

## Footer: the letters are the particles

`site/particles.js` adalah implementasi Canvas 2D asli, bukan component pihak ketiga:

1. Tunggu font Anton lokal siap.
2. Gambar SBS ke mask dengan ukuran aktual footer.
3. Sampling piksel mask menjadi titik; desktop dibatasi 6.200, ukuran kecil 2.800, DPR maksimal 2.
4. Saat hover, titik huruf yang sama menyebar dan bereaksi terhadap posisi kursor.
5. Saat pointer keluar, spring mengembalikan setiap titik ke posisi asal; mask tajam menggantikannya setelah settle.
6. `requestAnimationFrame` berhenti setelah huruf pulih dan saat footer di luar viewport/tab tidak aktif. Tidak ada loop idle di seluruh halaman.

Enter/Spasi dan tap dapat mengganti keadaan; Escape mengembalikan huruf. `prefers-reduced-motion` menampilkan wordmark DOM statis. Jika Canvas/metric tidak tersedia, SBS tetap terbaca. Efek visual bukan alasan menghalangi navigasi, form, atau tautan footer.

## Riset interaksi dan keputusan

- **Awwwards / Oryzo AI — Footer Interactive Particles.** Footer sebagai area interaksi, bukan sekadar bar copyright. [1](https://www.awwwards.com/inspiration/footer-interactive-particles-oryzo-ai)
- **Awwwards / Pragadheesh’s Showcase — Footer Hover WebGL Particles.** Referensi perilaku hover/partikel pada penutup halaman. [4](https://www.awwwards.com/inspiration/footer-hover-webgl-particles-pragadheeshs-showcase)
- **21st / Cursor Driven Particles Typography.** Deskripsi perilaku canvas, dispersion dan spring return. Komponen sumbernya tidak diambil; SBS tidak memakai React/Tailwind/WebGL atau kode dari akun berlangganan. [4](https://21st.dev/@harshjadhavconnect/components/cursor-driven-particles-typography)
- **Adobe / Design trends 2026.** Tipografi ekspresif, komposisi editorial dan layer manusiawi menjadi dasar hirarki; sumber riset awal dan keputusan kedua pilot ada di [DESIGN-DIRECTION.md](DESIGN-DIRECTION.md).

Halaman Awwwards dan 21st di atas berhasil diambil pada 8 Desember 2026. Tangkapan portfolio publik dilihat secara privat untuk riset; tidak dibundel. Contoh gallery grid yang generik tidak dijadikan arah. Oversized typography, stack, dan partikel adalah pola yang telah ada, bukan klaim penemuan baru tahun 2026. Tidak ada artwork, kode, video, logo, atau screenshot milik sumber riset yang disalin ke deliverable.

## Source & build

- `site/index.template.html`: struktur dan simbol SVG.
- `site/site.css`: keseluruhan visual/responsive layout.
- `site/site.js`: deck, menu, dialog, route selection, install tabs.
- `site/particles.js`: particle footer dan fallback.
- `site/brand-form.html` + `brand-form.js`: kandidat lokal; consent/invalidation tetap eksplisit.
- `tools/build_guide.py`: compiler Python standard library; menyematkan font/OFL, foto, CSS, JS dan token pilot.

```bash
python tools/build_guide.py
npm run test:guide
python -m unittest discover -s tests -v
```

Buka HTML hasil build langsung; tidak perlu server, CDN, bundler, atau Node di perangkat pembaca. Jika viewer membatasi clipboard/unduhan, JSON terlihat tetap dapat dipilih/disalin, atau HTML dibuka di browser lokal. Tidak ada request jaringan otomatis, browser storage, analytics, cookie atau penulisan ke vault.

Hasil verifikasi tersimpan di [TEST-REPORT.md](TEST-REPORT.md) dan `browser-test-results.json`. Semua itu adalah **hasil teknis**, bukan persetujuan estetika.
