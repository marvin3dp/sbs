# 03 · Menerjemahkan referensi menjadi visual system yang orisinal

## Pembacaan dua referensi yang diberikan

**Referensi pertama — bold editorial / high-energy creative studio**
- Fotografi lifestyle/editorial dengan bayangan gelap dan depth; beberapa still-life/mockup.
- Headline sans condensed sangat dominan; italic serif sebagai kontras karakter.
- Dasar hitam/putih dengan neon lime sebagai pengikat, diselingi warna latar tegas.
- Gestur loop besar berulang, label mikro, konsistensi sudut header/footer.
- Campuran photo-led, typography-led, service list, dan objek fisik; tidak semua tile sama.

**Referensi kedua — warm editorial / tactile studio journal**
- Krem-kertas, hitam, dan merah vermilion; nuansa lebih human dan analog.
- Headline besar, blok teks kontras, anotasi garis/lingkaran, potongan foto.
- Subjek studio, proses, orang, alat, detail, material, dan interior.
- Tekstur tipis, crop berani, variasi skalanya terkontrol.
- Identitas feed muncul melalui type/color/photo treatment, bukan lewat foto yang sama berulang.

**Yang dapat ditransfer:** hirarki, kontras, ritme, mood foto, negative space, peran tipografi, sistem aksen. **Yang tidak ditransfer begitu saja:** nama/logo, slogan, wajah orang, copy asli, gambar milik pihak lain, layout identik, tekstur berlisensi, atau klaim portofolio.

Foto unggahan tidak dibundel dalam repo publik. Analisis di atas adalah interpretasi visual, bukan klaim tentang pemilik, font pasti, nilai HEX pasti, atau teknik asli pembuatnya.

## Framework kreatif: BRIEF → ROUTE → SYSTEM → PILOT → APPROVAL → BATCH → PROOF

1. **BRIEF:** siapa, tujuan, satu pesan, CTA, batasan, tolok ukur penerimaan.
2. **ROUTE:** dua pendekatan yang benar-benar berbeda dalam komposisi/mood; jelaskan trade-off untuk audiens.
3. **SYSTEM:** token warna/font/spacing, aturan foto, signature, ritme feed, elemen terkunci.
4. **POST:** tiap tile punya peran konten dan layout; tidak semua perlu headline atau foto.
5. **PROOF:** gambar aktual, keterbacaan 360px, crop, fakta, hak, dan persetujuan.

Sebelum memperluas POST menjadi batch: satu pilot aktual per profil, bandingkan dengan referensi, lalu minta approval manusia. Baca [09-style-calibration.md](09-style-calibration.md). Jangan mencampur kedua keluarga visual.

Ini framework kerja kreatif, bukan dependency software. Kombinasikan dengan state machine runtime agar keputusan tidak meloncat.

## Creative contract dan acceptance criteria

Tuliskan sebelum produksi:
- Pengguna ingin audiens memahami/merasakan/melakukan apa?
- Elemen yang wajib dipertahankan: warna HEX, nama/ejaan, produk, logo, fakta.
- Elemen yang boleh divariasikan: crop, urutan, motif, skala, pose fiktif, treatment cahaya.
- Hal yang dilarang: neon, wajah, promosi palsu, template terlalu corporate, dsb.
- “Sesuai” dinilai dari checklist yang disetujui, bukan jaminan engagement atau 100% kepuasan.

## Mode improvisasi

| Mode | Boleh | Harus minta persetujuan baru |
|---|---|---|
| Strict | Variasi spacing/crop yang tidak mengubah elemen terkunci | Arah foto baru, perubahan copy/palet/layout inti |
| Balanced | Rotasi layout, skala, crop, variasi dalam token yang sudah disetujui | Font/palet baru, identitas/produk, klaim, perubahan arah visual |
| Exploratory | Menawarkan konsep di luar kebiasaan sebagai proposal | Tetap semua perubahan invariant brand dan final route; bukan izin langsung eksekusi |

Mode tidak pernah mengizinkan pemalsuan fakta, penggunaan aset tanpa hak, atau melewati approval.

## Rhythm untuk feed-series 9 post

Contoh pola, bukan aturan wajib:

| Slot | Peran | Visual |
|---|---|---|
| 1 | Brand hook | Photo + headline |
| 2 | Positioning | Type poster warna primary |
| 3 | Process/story | Light editorial + foto |
| 4 | Insight | Type/serif terang |
| 5 | Human/process | Photo gelap dengan gagasan berbeda |
| 6 | Service/education | List card atau micro-carousel cover |
| 7 | Detail/proof | Objek/foto detail; bukti nyata jika disebut proof |
| 8 | Perspective | Type gelap/serif |
| 9 | CTA | Photo atau poster kontras |

Usulkan komposisi kira-kira 40–60% photo-led, sisanya type/list/editorial; sesuaikan isi, jangan memaksakan persentase. Hindari tiga tile bersebelahan yang sama skala dan tone, foto identik lebih dari dua kali dalam sembilan post, serta signature yang menutupi pesan. Referensi screenshot adalah presentasi feed, bukan instruksi untuk membuat gambar grid sebagai final.

Grid preview runtime menempatkan `p01` di kiri atas secara urutan desain. Feed nyata umumnya dipengaruhi urutan posting, item baru, pinned posts, dan UI. Jika ingin komposisi tertentu, sepakati urutan upload terpisah dan cek di akun—jangan menjanjikan puzzle feed tetap utuh.

## Sistem layout bawaan dan ruang ekstensi

- `photo-headline`: full-bleed photo, gradient treatment, headline, CTA.
- `type-poster`: warna solid, display/serif, subhead, signature opsional.
- `split-editorial`: headline bagian atas, jendela foto, catatan, CTA.
- `list-card`: heading dan maksimal empat item/kartu.
- `editorial-bold-photo`: foto penuh, type uppercase rapat, gestur besar mengikuti brand.
- `editorial-warm-collage`: foto berlapis, paper, label besar; annotation dan detail crop opsional yang direncanakan.
- `editorial-urban-emerald`: foto street low-key beraksen selektif, headline slab dominan, script aksen, dan footer garis tipis.
- `editorial-kinetic-run`: foto motion/trail/track, headline brush ekspresif, tag aksen, dan strip jadwal atletik.
- `editorial-studio-ad`: foto studio/outdoor bersih, tipografi grotesque rapat berpadu italic serif, dan pil aksi membulat.
- `editorial-swiss-grid`: kertas/kobalt/karbon dengan modul garis tegas, display geometris, dan katalog monospasi.
- `editorial-atelier-plum`: burgundy plum dalam dengan hairline emas, serif Didone kontras tinggi, dan ruang editorial tenang.
- `editorial-riso-lilac`: kertas lilac bertekstur dengan bingkai offset ink-violet/coral, display Syne lebar, dan titik halftone.
- `editorial-quiet-luxe`: batu limestone hangat dengan siku bracket perunggu tipis, serif Cormorant tenang, dan ruang galeri lapang.
- `editorial-organic-form`: linen oat dengan jendela foto melengkung bertema keramik/botani, serif Fraunces lembut, dan palet hijau lumut.
- `editorial-y2k-pop`: indigo siber beraksen cyan elektrik dan perak es, display Chakra Petch bersudut 45°, dan bingkai dialog/starburst ala tahun 2000-an.
- `editorial-bauhaus-mod`: oker Bauhaus hangat dan krem arsitektur, display Bricolage Grotesque geometris ekspresif, serta modul lingkaran target.
- `editorial-type`: headline sangat besar + kontras italic serif.

Tiga belas grammar editorial hanya mendukung portrait 3:4/4:5. `detail_crop` adalah koordinat relatif 0..1, bukan crop piksel hardcoded untuk semua foto. Annotation adalah copy yang perlu disetujui, bukan slogan dekoratif bawaan.

Ukuran teks tidak boleh turun di bawah batas renderer untuk memaksa copy panjang. Explicit line breaks dipertahankan; teks tanpa line break boleh di-wrap tanpa mengubah kata. Bawa desain custom (collage kompleks, torn-paper, photo retouch, multi-asset mockup) ke compositor tambahan yang tersedia; runtime tidak mengklaim semua gaya referensi sudah diprogram.

## Ketika hasil terasa “bukan brand saya”

Jangan langsung generate ulang semua. Tanyakan pilih satu masalah utama: mood foto / warna / type / kepadatan / terlalu ramai / terlalu generik / pesan. Tunjukkan revisi A yang memperbaiki masalah utama dan revisi B yang sedikit lebih berani. Pertahankan keputusan yang sudah sesuai dan periksa budget sebelum regenerasi.
