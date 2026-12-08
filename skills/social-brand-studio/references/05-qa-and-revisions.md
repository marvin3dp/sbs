# 05 · QA berlapis dan revisi yang terarah

## Lapisan A — pemeriksaan otomatis yang benar-benar ada

Runtime memeriksa:
- Schema/placeholder/kelengkapan dan urutan approval; snapshot brand dan fingerprint section.
- ID/jumlah post, asset bindings, kepemilikan logical per-brand, status hak/consent yang dicatat, dan hash aset.
- Dukungan karakter font; teks tidak muat menyebabkan error, bukan truncation.
- Kesamaan kata pada source text layer terhadap headline/subhead/CTA/annotation/list yang disetujui. **Ini bukan OCR gambar hasil akhir.**
- Bounding box teks dan margin internal; dimensi RGB; embedded sRGB pada PNG/JPEG.
- Sampel kontras latar di bawah glyph (persentil ke-10, target internal 3:1 headline dan 4.5:1 teks lain). Ini heuristik desain, bukan sertifikasi WCAG atau jaminan keterbacaan seluruh piksel.
- Hash file output dan manifest sebelum QA/final/export.

Pemeriksaan otomatis tidak memastikan: desain menarik, anatomi benar, fakta benar di dunia nyata, lisensi sah secara hukum, consent autentik, wajah/produk tetap persis, atau hasil unggahan Instagram tidak berubah. Status hak/consent berasal dari pernyataan operator, bukan verifikasi legal otomatis.

Untuk job multi-post, [style calibration](09-style-calibration.md) dilakukan sebelum batch. Hash/technical checks pilot tidak memberikan kelulusan estetika.

`qa run` mengisi automatic report saja. Ia tidak memberi approval final atau mengisi skor visual.

## Lapisan B — review gambar aktual oleh vision/manusia

Buka minimal:
1. Setiap file post pada ukuran penuh.
2. `phone-preview.jpg` (lebar 360px) dan preview kecil lain bila perlu.
3. Contact sheet untuk ritme, hierarki, dan redundansi.
4. `grid-preview.jpg` untuk perkiraan center crop 3:4.
5. Aset asli bila produk/orang/logo perlu dibandingkan.

Periksa:
- Typo, nama, ejaan, CTA, line break, dan caption sesuai copy yang disetujui.
- Teks benar-benar terbaca, tidak tenggelam pada foto/loop, tidak menutupi wajah/fitur produk.
- Anatomi tangan/wajah, perspektif, bayangan, refleksi, material, dan artefak generasi.
- Logo asli dan fitur/warna produk tidak berubah; foto fiktif tidak dinyatakan sebagai portofolio nyata.
- Warna brand/campaign override tepat; tidak ada font di luar persetujuan.
- Alt text menggambarkan gambar aktual, bukan hanya rencana prompt.
- Harga, waktu, diskon, statistik, testimoni, dan klaim punya sumber pengguna yang sesuai.
- Hak pakai, izin upload provider, consent identitas, lisensi font/stock, dan kebutuhan disclosure.
- Feed ada variasi terang/gelap, type/photo, skala, focal point; tidak repetitif hanya untuk tampak konsisten.

OCR opsional dapat dipakai sebagai pemeriksaan independen. Jika tidak ada, tulis “OCR tidak dijalankan”; baca teks pada gambar secara visual. Jangan memakai hasil layout JSON sebagai bukti bahwa OCR sudah dilakukan.

## Hard-failure policy

Satu kegagalan kritis langsung menahan final, walaupun rata-rata skor tinggi:
- typo/nama/angka salah;
- logo, identitas, atau produk salah;
- teks inti terpotong/tidak terbaca;
- fakta/testimoni/hasil bisnis dibuat-buat;
- hak/consent tidak jelas;
- artefak visual mencolok atau detail sensitif bermasalah;
- alt text tidak sesuai visual;
- format/urutan tidak memenuhi brief.

## Rubrik dan ambang

| Metric di JSON review | Bobot | Pertanyaan |
|---|---:|---|
| brand_alignment | 25 | Apakah keputusan visual/voice tepat untuk brand + override yang disetujui? |
| brief_accuracy | 20 | Apakah satu pesan, CTA, format, jumlah, dan fakta tepat? |
| hierarchy_legibility | 20 | Apakah pesan utama terbaca pada 360px dan crop aman? |
| photo_craft | 15 | Apakah aset/foto/material dan integrasi layout baik? Untuk type-only, nilai craft visual/komposisinya. |
| feed_rhythm | 10 | Apakah variasi dan hubungan antarpost mendukung sistem? Single post dinilai konsistensi dengan brand, bukan grid khayalan. |
| rights_accuracy | 10 | Apakah provenance, consent, logo/produk, klaim, dan alt text aman/tepat? |

Skor tiap metric 0–5; total bobot × skor/5. Lulus ≥85/100, semua metric ≥3, hard_failures kosong, semua critical checks `pass`. Reviewer tidak boleh menandai hak, copy, fakta, brand, dan alt text sebagai `not-applicable` untuk melewati pemeriksaan. Skor bersifat judgment, bukan metrik objektif kepuasan atau engagement.

Template review default **gagal/belum direview** agar tidak bisa dipakai sebagai auto-pass. Isikan observasi nyata dan catatan. Vision-agent boleh membantu review, tetapi persetujuan visual final tetap dari pengguna.

## Revision loop

Catat empat hal:
1. **Masalah spesifik:** “Headline kurang terbaca di kiri bawah”, bukan “kurang wow”.
2. **Perubahan terukur:** “Tambahkan panel gelap, pertahankan foto dan ukuran font”, bukan generate ulang semua.
3. **Elemen terkunci:** primary, logo, ejaan, harga, anatomi produk, keputusan yang sudah disukai.
4. **Scope:** hanya job / proposal aturan brand. Proposal permanen perlu diff + approval brand revisi baru.

Matriks pendek:
- Copy/layout tidak muat → revisi copy/direction, minta approval terkait; render ulang lokal dulu.
- Mood foto tidak sesuai → perbaiki prompt tunggal, cek budget, generate hanya aset yang gagal.
- Artefak produk → pakai foto asli/composite bila tersedia; jangan berulang mengandalkan prompt sama.
- Warna terasa salah → bedakan token HEX, dominasi area, grading foto, layar pengguna, dan kompresi platform.
- Hasil berulang melenceng → berhenti setelah dua putaran yang tidak membaik; tanyakan prioritas A/B.

Setiap render baru membatalkan visual review/final. Jangan menandai versi lama yang disetujui sebagai persetujuan versi baru.
