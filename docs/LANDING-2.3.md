# Landing 2.3 · Studio Index → Study Room

Dikerjakan dan diperiksa **8 Desember 2026 (UTC)**. Runtime tetap **2.0.0**. Ini revisi navigasi dan arsip studi pada HTML yang sebenarnya, bukan sekadar mockup atau prompt.

## Scope yang benar-benar diminta

- Desain ulang navbar desktop **dan** menu mobile/tablet untuk SBS.
- Empat tambahan per keluarga, **masing-masing foto baru + poster lengkap**; dua pilot asli dipertahankan.
- Total **10 karya: 5 Bold / Neon + 5 Warm / Editorial**. Semuanya dapat dicapai dari hero dan popup section **01 / THE VISUAL LANGUAGE**.
- Riset lalu improvisasi sesuai fungsi SBS; bukan salinan layout, code atau artwork referensi.

**Semua masih belum disetujui secara estetika.** Permintaan eksplisit delapan studi landing ini bukan approval feed klien, style calibration, brand memory atau produksi batch. Tidak ada vault yang ditulis, style/final approval yang dibuat atau publikasi sosial/remote yang dilakukan.

## Riset: apa yang benar-benar dibaca/dilihat

| Sumber | Pemeriksaan aktual dan prinsip yang dipelajari | Adaptasi / penolakan di SBS |
|---|---|---|
| Isaac León, Awwwards Redesign, **2022–24** [1](https://isaacleon.cargo.site/Awwwards-Redesign) | Teks case study dibaca dan diagram `w01.jpg` dibuka. Diagram memisahkan area, section, selected anchor dan CTA. | Lima destinasi bernomor, indikator lokasi aktual dan satu tindakan utama. **Tidak** menyalin floating capsule, mega-menu, search atau layout diagram. Ini sumber lama, bukan diklaim karya 2026. |
| Quentin Hocdé, Mobile Menu / gallery, **2026** [2](https://www.awwwards.com/inspiration/mobile-menu-quentin-hocde-2026) [3](https://www.awwwards.com/inspiration/3d-infinite-gallery-quentin-hocde-2026) | Halaman dibaca; rekaman menu 9.067s dan gallery 17.817s diunduh untuk meninjau **frame sampel**, termasuk menu tertutup/terbuka. Bukan audit interaktif situs langsung atau klaim menonton seluruh motion. | Menu memperoleh hirarki yang jelas, bukan hover-only navigation. Gallery 3D/infinite ditolak: sepuluh poster SBS lebih berguna dengan image contain, nomor pasti dan contact sheet. |
| Turco Design, Fullscreen Menu, **2024** [4](https://www.awwwards.com/inspiration/fullscreen-menu-turco-design) | Halaman dan frame dari clip menu aktual ditinjau, bukan thumbnail hero. | Perbandingan hirarki type; menu teks yang mengambang tanpa petunjuk fungsi tidak diambil. SBS menambahkan indeks workflow, penjelasan singkat dan konteks karya. |
| Mohnish Landge, Index Gallery, **2022** [5](https://www.awwwards.com/inspiration/index-gallery-mohnish-landge-nid-portfolio) | Dua screenshot **index desktop** aktual dibuka: kelompok academic/client/personal, ruled separators dan ritme thumbnail. Bukan pengujian layout mobile langsung. | Prinsip pengelompokan arsip berguna. SBS memakai dua keluarga studio dan lima print per board, bukan menyalin copy, susunan atau identitas portfolio tersebut. |
| Savvi / Something Great, **2026** [6](https://the-brandidentity.com/project/something-great-designs-a-property-brand-that-doesnt-look-like-one) | Artikel dibaca: hubungan audiens, natural casting, fotografi cahaya alami dan kontras hirarki type. Foto proyek tidak dipakai atau diklaim telah diaudit. | Foto Warm diarahkan lebih dekat dan tidak berpose seperti iklan korporat. Tidak memakai font komersial, warna, wordmark, foto atau copy Savvi. |
| Levrant / Studio Bright Green, **2026** [7](https://the-brandidentity.com/project/how-studio-bright-green-rebranded-heritage-architecture-to-levrant) | Kedua chunk artikel dibaca: keputusan berangkat dari praktiknya, material, cahaya, proporsi dan ruang negatif. Foto proyek tidak dibundel. | Prop konkret studio—kertas, metal, meja, kursi—menjadi subjek; bukan decor acak. Casting/crop dan komposisi tetap interpretasi baru dari dua referensi pengguna. |
| W3C WAI-ARIA APG [8](https://www.w3.org/WAI/ARIA/apg/patterns/carousel/) [9](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) | Pola carousel dan modal dibaca, termasuk bagian lanjutan carousel. | Manual prev/next, pelabelan slide, fokus stabil, dialog native, background inert, Escape, containment dan focus return. Bukan klaim sertifikasi WCAG atau implementasi contoh APG baris-per-baris. |

NOVA/HERGROUND unggahan pengguna juga dibuka ulang sebagai sumber primer untuk **bahasa visual**, bukan identitas yang dipindahkan. Screenshot/clip riset, artwork sumber dan unggahan asli tetap di luar paket.

## Rancangan original SBS

### 1. Desktop: a ruled studio masthead

Identitas SBS di kiri, lima kolom tujuan bernomor di tengah, dan `Mulai brief` di kanan. Destinasi **Visuals / Workflow / Brand file / Agent kit / Notes** benar-benar menuju section yang ada. Lokasi aktif mengikuti scroll, bukan status completion palsu. Tanpa fake clock, lokasi kota, klien atau badge instalasi yang belum terjadi.

### 2. Mobile + tablet: Studio Index

Pada lebar **≤1100px**, navigasi berpindah menjadi dialog layar penuh. Bukan dropdown tiga tautan yang sekadar diperbesar. Tablet mempunyai dua kolom: konteks tipografi + dua print kecil, lalu lima tujuan dengan penjelasan. Phone menyusun ulang menjadi satu kolom yang ringan. Footer menu menjelaskan local/no-autosave dan memberi jalur ke agent.

Native modality, Tab/Shift+Tab containment, tombol X simetris, Escape, scroll-lock yang dipulihkan, fokus kembali ke pemicu, dan fokus heading sesudah memilih tujuan diterapkan. Resize ke desktop menutup indeks agar tidak menyisakan modal tersembunyi atau scroll-lock.

### 3. Hero: one family on the light table

Tiga slot cetak menampilkan **karya asli**: satu di depan dan dua pendamping dari keluarga yang sama. Tombol panah berjalan melalui **seluruh 10 karya**; filter keluarga mengingat posisi masing-masing. Lima thumbnail sesuai keluarga aktif memberi akses langsung. Poster depan membuka pembesaran karya yang tepat.

Ada count 01–10, nama keluarga, kode dan judul karya; keyboard panah/Home/End, roving thumbnail focus dan horizontal swipe. Tidak ada autoplay, scroll-jacking atau pergantian gambar tanpa tindakan. Sentuhan vertikal tetap melakukan scroll halaman. Horizontal gesture ditangani tanpa memakan tap berikutnya.

### 4. Section 01: registered prints → Study Room

Kedua board tetap memakai token asli posternya. Setiap board ditambah **print register lima poster** yang langsung membuka karya masing-masing. Popup kini memiliki:

- Dua keluarga yang jelas, lima thumbnail per keluarga, dan navigasi seluruh 10 karya.
- Poster utuh, **unfiltered** dan tidak diregangkan; dimensi asli 1080×1440.
- Judul, composition note, art direction, palette dan status per karya.
- Native focus/scroll behavior; previous/next tidak memindahkan fokus dari kontrolnya.
- CTA ke Brand File yang tetap **tidak** memilih warna, memberi memory consent atau membuat approval.

## Sepuluh karya, bukan satu template sepuluh kali

| ID | Karya | Komposisi |
|---|---|---|
| BN—01 | Ide berani. Arah baru. | Pilot asli, tidak diubah: fashion crop, condensed manifesto, lime loop |
| BN—02 | Bukan main aman. | Potret hard-flash, type kiri dominan, gestur bawah yang menjaga wajah |
| BN—03 | Ideas, made real. | Lime field, condensed–italic contrast, photographic material window |
| BN—04 | Make your move. | Panel lime vertikal, crop arsitektural, directional arrow dan ruang type terpisah |
| BN—05 | Stay curious. | Street frame di atas, lime typographic coda di bawah, serif sebagai counterpoint |
| WE—01 | Desain dengan maksud. | Pilot asli, tidak diubah: paper collage, label kontras, foto proses |
| WE—02 | Ide punya cerita. | Potret hangat hampir hitam, cream type, listening note dan vermilion gesture |
| WE—03 | Ruang untuk ide. | Field-note collage, still life, label bertingkat, detail crop dan asterisk |
| WE—04 | Orang dulu. Baru idenya. | Conversation frame yang lapang, headline di kaki halaman, penekanan analog |
| WE—05 | Detail punya arti. | Sampul vermilion, condensed–italic type, detail material kursi |

Delapan foto baru benar-benar dibuat dengan native image tool, bukan diambil dari situs riset. Output tool aktual **1024×1024**. JPEG sumber sRGB disertakan utuh; crop proporsional dipilih saat komposisi ke **1080×1440**, tidak meregangkan foto atau mengaku resolusi native lebih tinggi. Semua figur adalah dewasa fiktif, bukan klien/portofolio nyata.

Font yang sudah berlisensi OFL di paket dipakai kembali: Anton, Barlow/Barlow Condensed dan Instrument Serif. Typografi, shape, curve, copy dan cropping ditata lokal. SVG menyimpan teks editable, font embedded dan satu foto embedded yang dapat dipakai oleh beberapa crop.

## Struktur sumber dan reproduksi

- `site/navigation.html`, `site/hero-archive.html`, `site/study-room.html`: struktur komponen asli.
- `site/archive.css`, `site/archive.js`: layout dan interaksi navigasi/arsip.
- `examples/landing-studies/manifest.json`: sepuluh ID stabil, provenance, hash, scope dan status unapproved.
- `examples/landing-studies/photos/`: delapan JPEG fotografi baru.
- `examples/landing-studies/posters/`: delapan poster lengkap, masing-masing PNG/JPEG/SVG/layout JSON.
- `tools/build_landing_studies.py`: compositor studi **landing-only**; tidak mengimpor runtime, membaca/menulis vault atau memberi approval. Tidak melakukan generasi foto baru.
- `tools/build_guide.py`: compiler **standard-library only**, memvalidasi manifest/hash/path dan menyematkan **setiap JPEG poster sekali saja**. Hero, menu, print register dan popup menunjuk tabel gambar yang sama.

```bash
# Tidak memerlukan network/Pillow/Node untuk compile HTML dari asset yang tersedia:
python tools/build_guide.py

# Opsional: tata ulang delapan studi dari foto yang sudah disertakan.
# Memerlukan Pillow sesuai requirements proyek, tidak memanggil generator:
python tools/build_landing_studies.py
python tools/build_guide.py

# Regresi browser opsional, setelah npm ci dan browser terpasang:
npm run test:guide
```

`site/brand-form.html`, `site/brand-form.js`, `site/desk.css`, implementasi dispatch, `site/particles.js`, kedua pilot dan **seluruh 52 file skill portabel** tidak diubah dari rilis 2.2. Alur tiga tahap, lima HEX eksplisit, kontras, font/memory consent, kandidat JSON, 26 pertanyaan dan instruksi instalasi tetap berfungsi.

## Verifikasi dan batas klaim

[TEST-REPORT.md](TEST-REPORT.md) mencatat hasil aktual. Poster, tampilan desktop/tablet/phone, menu dan pembesaran dibuka untuk pemeriksaan visual, bukan hanya diuji selector. Riset, QA, render dan mock tests **tidak sama dengan persetujuan estetika**. Browser diuji dengan Chromium dan emulasi touch; bukan klaim pengujian perangkat Safari/Firefox nyata. Instalasi/proprietary-agent, provider berbayar dan publikasi remote tidak diuji ulang atau diklaim otomatis berhasil.
