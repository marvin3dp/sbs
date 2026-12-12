# 09 · Kalibrasi visual sebelum produksi batch

**Prinsip utama: output teknis yang benar masih bisa menjadi desain yang buruk.** Jangan membalas penolakan visual dengan jumlah tes yang lulus. Perbaiki keputusan desain, tunjukkan gambar aktual, lalu minta penilaian pengguna.

## Enam profil, bukan satu campuran

Baca JSON sesuai arah yang dipilih:
- `assets/style-profiles/bold-neon.json`: condensed uppercase rapat, foto sinematik gelap, bidang warna kuat, serif kontras, gesture berskala besar.
- `assets/style-profiles/warm-editorial.json`: paper/ink, label/headline dominan, foto manusia/proses/material, collage, anotasi.
- `assets/style-profiles/urban-emerald.json`: street fashion/detail bernuansa olive-charcoal gelap, aksen emerald selektif, slab-serif outline + script kuas.
- `assets/style-profiles/kinetic-run.json`: motion blur/track/grain, tipografi brush ekspresif + gema outline, tag pasir, dan strip jadwal run club.
- `assets/style-profiles/studio-ad.json`: potret sunlit/cobalt/terakota, grotesque rapat berpadu italic serif, tajuk studio tengah, dan tombol pil krem.
- `assets/style-profiles/swiss-system.json`: arsitektur & objek industrial, grid modular beraturan, Space Grotesk + monospasi teknis, alabaster & kobalt.
- Contoh yang benar-benar dirender: `assets/style-profiles/previews/*.jpg`. Ini studi brand fiktif, **bukan** hasil pengguna yang sudah disetujui atau foto produksi untuk brand baru.

Jika pengguna meminta keduanya, buat dua profil/job terpisah dan satu pilot per profil. Jangan menyatukan neon lime, krem, dan merah menjadi palet kompromi. Nilai warna pada profil referensi adalah kandidat demo, bukan default brand. Primary pengguna tetap berasal dari jawaban yang dikonfirmasi. Penyesuaian warna ke brand bisa mengubah treatment; jelaskan trade-off dan kalibrasi ulang, jangan diam-diam menyalin palet contoh.

## 1. Baca referensi sebagai sistem keputusan

Sebelum membuat layout, tulis observasi singkat yang konkret:

| Sumbu | Yang dicatat |
|---|---|
| Tipografi | Condensed/normal, berat, uppercase/sentence case, cap-height, leading, lebar baris, luas bidang headline; font pasti hanya jika terverifikasi |
| Fotografi | People/object/process/mockup; arah cahaya, kontras, material, framing; posisi wajah/produk terhadap type |
| Komposisi | Asimetri, overlap, area dominan/padat, negative space yang punya fungsi, header/footer, area crop |
| Warna | Proporsi area, terang/gelap, bidang solid versus warna foto; bedakan aksen dari background |
| Gesture | Skala, jalur, hubungan dengan type/focal point; bukan sekadar keberadaan garis dekoratif |
| Ritme | Photo-led/type-led/object-led, variasi skala dan densitas, perbedaan antarbaris feed |

Jangan mengganti analisis ini dengan lima kata sifat seperti “modern, premium, clean, bold, aesthetic”. Jangan menyimpulkan font atau HEX yang persis hanya dari screenshot.

## 2. Rancang satu pilot yang representatif

- Pilih pesan pendek dengan line breaks yang memang dirancang, bukan copy panjang yang otomatis diperkecil.
- Untuk dua referensi ini: headline uppercase condensed harus terasa dominan. Cek di thumbnail; jangan menyisakan sebagian besar frame kosong tanpa peran komposisi.
- Pilih crop sebelum meletakkan type. Area foto yang penting harus tetap terbaca setelah semua layer ditumpuk.
- Buat foto orisinal atau gunakan aset berizin. Hasilkan **foto saja**, lalu compose kata dan logo persis secara terpisah.
- Mulai dengan satu layout representatif, bukan seluruh feed. Gambar/objek berbeda membutuhkan keputusan berbeda—jangan membangun sembilan post dari satu crop.
- Copy sekunder, termasuk `annotation`, perlu persetujuan. Jangan menyelipkan slogan/claim generik di luar copy yang disetujui.
- Jangan menambahkan logo referensi, penghargaan, statistik, testimoni, atau kampanye klien fiktif.

### Grammar compositor v2

| Layout | Peran dan batas |
|---|---|
| `editorial-bold-photo` | Full-bleed photo, headline besar di kiri, gesture besar jika signature loop dipilih; focal point harus cocok |
| `editorial-warm-collage` | Paper, foto berbingkai miring, label hitam dominan, annotation opsional; detail crop hanya jika dipilih secara sadar |
| `editorial-urban-emerald` | Street/detail chiaroscuro + headline slab kontras, aksen script & footer garis tipis |
| `editorial-kinetic-run` | Motion/track/charcoal grain + headline brush ekspresif, tag aksen & strip jadwal |
| `editorial-studio-ad` | Studio/outdoor bersih + grotesque rapat & italic serif, tajuk tengah & pil CTA |
| `editorial-swiss-grid` | Grid modular beraturan + display geometris & telemetry monospasi |
| `editorial-atelier-plum` | Bingkai hairline emas + serif Didone kontras tinggi pada latar burgundy plum |
| `editorial-riso-lilac` | Kertas lilac bertekstur + bingkai offset coral & display Syne lebar |
| `editorial-quiet-luxe` | Batu limestone hangat + siku bracket perunggu & serif Cormorant tenang |
| `editorial-organic-form` | Linen oat + bukaan foto melengkung & serif Fraunces pada nuansa lumut/zaitun |
| `editorial-y2k-pop` | Layar indigo/perak es + display Chakra Petch bersudut & bingkai dialog/starburst krom |
| `editorial-bauhaus-mod` | Blok oker Bauhaus & krem hangat + display Bricolage Grotesque & geometri lingkaran |
| `editorial-type` | Display sangat besar + italic serif, kontras bidang warna, signature yang mengikuti brand |

Tiga belas grammar mendukung 1080×1440 dan 1080×1350 saja. Layout standar tetap tersedia untuk square/story. Jika crop, jumlah aset, logo, atau isi tidak cocok, buat komposisi custom menggunakan tool yang tersedia; jangan memaksanya masuk template.

Typography tokens: `bundled:impact` = Anton; `bundled:ui` = Geist; `bundled:serif` = Instrument Serif Italic; `bundled:slab` = Arvo Bold; `bundled:script` = Kaushan Script; `bundled:brush` = Knewave; `bundled:marker` = Caveat Brush; `bundled:tight` = Inter Tight Bold; `bundled:swiss` = Space Grotesk Bold; `bundled:mono` = Space Mono Bold; `bundled:didone` = Bodoni Moda Bold; `bundled:syne` = Syne ExtraBold; `bundled:cormorant` = Cormorant Garamond SemiBold; `bundled:fraunces` = Fraunces Bold; `bundled:chakra` = Chakra Petch Bold; `bundled:bricolage` = Bricolage Grotesque ExtraBold. Semua font punya OFL yang dibundel. Token Barlow lama tetap berlaku untuk profile yang sudah memilihnya; update skill tidak mengganti font brand yang disetujui.

`detail_crop` pada direction adalah `[left, top, right, bottom]` relatif 0..1. Lihat foto aktual, pilih detail bermakna, dan pastikan right>left/bottom>top. Jika tidak ada detail yang bagus, abaikan/null; thumbnail dekoratif acak lebih buruk daripada tidak ada.

## 3. Buka hasil dan bandingkan

Lihat file penuh, preview 360px, dan referensi asli bila tersedia. Bandingkan:
1. Apakah headline punya berat dan proporsi yang setara dengan arah referensi, bukan hanya font yang sama-sama condensed?
2. Apakah leading dan pemenggalan katanya terasa dirancang? Apa yang terbaca pertama/kedua/ketiga?
3. Apakah foto masih hidup atau menjadi stok generik yang ditempel pada template?
4. Apakah gesture menyatukan komposisi tanpa memotong wajah, logo, atau pesan inti?
5. Apakah densitas dan negative space disengaja? Bagian mana yang sekadar kosong?
6. Apakah profil A dan B benar-benar berbeda secara grammar, bukan hanya ganti warna?
7. Apakah semua tulisan dan detail foto masuk akal di layar kecil?

Catat 3–5 observasi aktual dan hal yang masih perlu pengguna putuskan. Gunakan `assets/templates/style-probe-review.md`. Jangan mengarang skor visual dari prompt atau mengisi semua checklist pass dari JSON layout. Jangan mengklaim ritme satu feed terbukti dari satu pilot.

## 4. Gerbang yang benar-benar diimplementasikan

Sesudah brand/brief/direction/copy approved dan aset pilot tersedia:

```bash
python "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job render \
  --brand brand-anda --job campaign-01 --post p01
```

Ini menyimpan `probes/`, bukan final render batch. Tampilkan gambar aktual kepada pengguna. Jika pemeriksaan otomatis gagal, status `STYLE_PROBE_NEEDS_FIX`; perbaiki, bukan meminta approval untuk mengabaikannya.

Hanya setelah pengguna menyetujui pilot yang ditampilkan:

```bash
python "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve \
  --brand brand-anda --job campaign-01 --phase style \
  --by pemilik-brand --evidence 'Ringkasan persetujuan nyata atas file/versi pilot yang dilihat.'
# Baru boleh render seluruh job:
python "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job render \
  --brand brand-anda --job campaign-01
```

- Untuk **setiap job count>1**, full-batch render dan verifikasi/ekspor mensyaratkan style approval yang fingerprint-nya masih cocok dengan manifest dan file pilot.
- Generasi melalui CLI juga menahan post non-pilot sebelum approval. Reservation multi-post harus menyebut `--post`; sebelum ada pilot, post pertama menjadi calon pilot. Native image tool yang dipanggil di luar CLI tidak bisa dicegah oleh runtime—agent tetap wajib mengikuti disiplin ini.
- Perubahan brief/direction/copy, penggantian aset pilot, atau render ulang pilot membatalkan style approval. Melampirkan aset post lain tidak membatalkan pilot yang tidak berubah.
- Single post boleh langsung dirender; hasil tunggal itu sendiri menjadi contoh aktual untuk ditinjau sebelum final approval.
- Style approval bukan QA/final approval dan bukan izin publish. Tidak ada authenticator identitas dalam CLI; `--by/--evidence` hanya audit lokal.
- Upgrade dari v1: batch lama tanpa style proof perlu pilot + persetujuan baru; jangan memigrasikan status secara otomatis atau menyebut fixture lama sebagai approval pengguna.

## 5. Baru perluas menjadi feed

Rancang variasi nyata setelah arah disetujui. Untuk 9 post, pertimbangkan ≥4 keluarga komposisi bila isinya mendukung: photo-led, type/serif, object/mockup, process/collage. Gunakan aset berbeda untuk peran foto berbeda; jangan mengulang satu foto lebih dari dua kali tanpa alasan yang disetujui. Detail crop dalam satu collage boleh berasal dari foto utama jika memang menambah cerita, bukan filler.

Jangan menghasilkan semua foto dan sembilan desain dulu, lalu baru mengetahui pengguna tidak menyukai pilot. Setiap batch masih harus melewati QA dan persetujuan final dari gambar aktual.
