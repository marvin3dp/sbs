# 01 · Q&A adaptif sebelum agent bekerja

## Tujuan: alignment, bukan kuesioner panjang

Bagi discovery menjadi tiga putaran. Maksimal 3–4 pertanyaan per putaran; satukan pertanyaan yang saling berkaitan. Ambil jawaban dari percakapan yang sudah ada; jangan menanyakan ulang hanya karena formatnya belum JSON. Pilihan jawaban hanya alat bantu—jawaban bebas tetap sah.

**Putaran 1 — Identitas dan hasil yang diinginkan**
1. Brand tersimpan mana, atau brand baru? Boleh simpan profil lokal untuk penggunaan berikutnya?
2. Nama, penawaran, pembeda, dan audiens utama?
3. Tujuan konten sekarang, satu pesan utama, dan tindakan yang diinginkan?

**Putaran 2 — Visual yang benar-benar disukai**
1. Primary color apa? HEX, logo, atau perlu dua usulan palet? Tentukan secondary/accent/background/text, bukan primary saja.
2. Dari contoh, suka bagian mana: foto, headline condensed, serif, loop, anotasi, gradasi gelap, kertas hangat? Apa yang justru tidak diinginkan?
3. Font/logo milik brand tersedia? Hak pakai jelas? Gaya foto dan batas retouch apa?
4. Bahasa, karakter suara, caption/CTA, dan larangan brand?

**Putaran 3 — Rencana produksi dan batas kendali**
1. Single / feed-series / carousel / static story; jumlah, platform, rasio, manual vs scheduler/API?
2. Foto asli, AI, stock berlisensi, atau kombinasi? Produk/wajah/kemasan mana harus dipertahankan?
3. Strict, balanced, atau exploratory? Apa yang terkunci? Maksimal berapa percobaan dan estimasi USD?
4. Ada fakta, harga, testimoni, tanggal, sumber klaim, jadwal/timezone, atau batasan legal?

Tidak semua harus ditanyakan terpisah. Untuk brand berulang: pilih brand → konfirmasi perubahan saja → brief baru → ringkasan. Jika pengguna memberi brand guide lengkap, ekstrak kandidat lalu minta konfirmasi konflik/ketidakpastian, bukan meminta mengisi ulang.

## Perilaku untuk jawaban yang ambigu

| Jawaban pengguna | Tindak lanjut yang tepat |
|---|---|
| “Bebas, yang bagus” | Usulkan dua opsi dengan alasan, tandai keputusan yang belum disetujui. Jangan anggap bebas = izin mengarang fakta. |
| “Warna hijau” | Tawarkan dua HEX yang berbeda karakter dan swatch; tanyakan pilihan. |
| “Ambil warna dari logo” | Ekstrak kandidat dengan `palette`, minta primary yang dipilih dan kombinasi kontrasnya. |
| “Mirip referensi” | Tanya apa yang disukai/tidak dan toleransi kemiripan; terjemahkan prinsip, bukan salin merek/layout utuh. |
| “Saya tidak punya logo” | Tawarkan wordmark teks dengan font berlisensi; bukan membuat trademark final tanpa scope terpisah. |
| “Gunakan foto orang ini” | Tanyakan kepemilikan, izin pemrosesan, consent identitas, dan apakah boleh dikirim ke provider. |
| “Pakai warna ini untuk promo” | Konfirmasi khusus campaign atau perubahan permanen brand. Default: campaign saja. |
| “Jangan banyak tanya” | Gabungkan pertanyaan kritis dalam satu ringkasan keputusan. Gunakan default hanya setelah dinyatakan dan disetujui. |

## Field mapping dan persistence

Bank pertanyaan terstruktur: `assets/onboarding.questions.json` (26 pertanyaan brand/job/approval termasuk style calibration). Mapping menggunakan field profil atau brief. Pertanyaan `brand_id` memilih folder, bukan properti profile JSON. Mapping berkoma berarti satu jawaban perlu diurai ke beberapa field.

- Jawaban yang belum pasti: pegang sebagai kandidat dalam percakapan.
- Setelah izin memory: boleh simpan **draft** profil lengkap/parsial.
- Sebelum produksi: konfirmasi ringkasan; profil harus lengkap dan disetujui.
- Penolakan memory: jangan menulis brand permanen. Jika perlu render, minta izin direktori sementara dan persetujuan menghapusnya setelah hasil dipindahkan.
- Jangan menyimpan raw chat, email, nomor telepon, atau kunci API hanya karena kebetulan muncul di jawaban.

## Default yang boleh diusulkan, tidak boleh diasumsikan diam-diam

- Bahasa Indonesia; satu pesan utama; copy ringkas.
- Export 4:5 untuk feed sebagai preset konservatif, bukan klaim bahwa format lain tidak didukung.
- Balanced improvisation, tanpa auto-publish.
- Font OFL bawaan setelah persetujuan; primary/accent tidak pernah diambil otomatis dari brand demo.
- Budget API 0 sampai pengguna menyetujui nominal dan jumlah percobaan.
- Jangan menampilkan orang yang bisa dikenali jika kebijakan identitas belum disetujui.

## Contoh percakapan singkat

**Agent:** Primary color sudah ada HEX-nya atau mau saya usulkan dua palet? Dari referensi, Anda lebih menyukai headline tebal dan loop, atau nuansa paper editorial dan anotasinya?

**Pengguna:** Primary #254D3B. Saya suka paper editorial, tanpa neon.

**Agent:** Baik, primary #254D3B saya catat sebagai kandidat brand. Saya usulkan background #F3EFE5, text #17251D, secondary #B9C4AF, accent #C55C3D. Ini usulan, belum saya tetapkan. Boleh pakai kombinasi ini? Apakah aksen oranye hanya untuk campaign ini atau permanen?

**Pengguna:** Setuju permanen.

**Agent:** Simpan profil draft dengan izin memory; tampilkan keseluruhan identitas dan minta approval brand. Jangan menganggap persetujuan palet sekaligus menyetujui headline atau hasil visual yang belum ada.
