# Landing 2.2 · Brand File → Studio Dispatch

**Ditinjau dan dibuat 8 Desember 2026. Skill/runtime tetap 2.0.0.**

Permintaan revisi ini khusus seluruh isi `03 / YOUR BRAND, FIRST` dan `04 / TAKE IT TO YOUR AGENT`: cari ide yang tepat untuk SBS, rancang ulang dan improvisasikan, jangan menyalin tampilan riset. Ini bukan izin produksi feed atau persetujuan dua pilot.

## Gagasan yang mengikat keduanya

**Brand File → Studio Dispatch**: isi sebuah berkas identitas, lalu bawa sistem kerjanya ke agent pilihan. Bahasa visual berasal dari objek yang benar-benar dipakai produk: profil, indeks langkah, token warna, draft JSON, instruksi dan alamat agent.

Bukan replika dashboard SaaS, tampilan Mac Terminal, formulir contact-agency, tiket penerbangan, atau klaim bahwa sebuah instalasi sudah berhasil. SBS tetap paper/ink/lime, dengan Anton, Instrument Serif dan Geist yang sudah ada. Warna brand pengguna tidak diturunkan dari warna antarmuka.

| Fungsi SBS | Bentuk visual yang dirancang |
|---|---|
| Kandidat identitas | Satu dossier dengan tab lime, tepi kertas dan label draft |
| Tiga kelompok isian | Indeks vertikal bernomor; menjadi tab horizontal di ponsel |
| Nama, bidang, visual dan suara | Identity proof yang mengikuti input, bukan sidebar penjelasan statis |
| Primary + empat token pendamping | Lembar token, swatch dan studi tipe; warna kosong tetap abu-abu |
| Warna/font/memory/feedback | Consent eksplisit, bukan progress bar yang menganggap semua keputusan selesai |
| Kandidat hasil form | Drawer JSON lebar penuh, dengan salin, unduh dan lanjut ke agent |
| Bank 26 pertanyaan | Tiga laci indeks native, dengan nomor, jumlah dan isi yang dapat dibuka |
| Skill portabel | Label dispatch dengan spine SBS, alamat target dan instruksi bertahap |
| Pilihan agent | Empat alamat: ketiganya / Claude Code / Codex / Cursor |
| Instalasi, doctor, percakapan | Tiga tahap yang mengganti isi instruksi, bukan status instalasi palsu |

## Riset: apa yang dibaca dan apa yang tidak diambil

Riset ditinjau pada Desember 2026; sumber yang lebih lama tidak diberi label seolah-olah baru terbit tahun ini.

### 1. OMOS / Studio Unthink — 6 Agustus 2026

[Studio Unthink makes OMOS’ identity from how its products are marked](https://the-brandidentity.com/project/studio-unthink-makes-omos-identity-from-how-its-products-are-marked)

Artikel lengkap dibaca. Hal yang relevan: penandaan dalam proses produksi dan dokumen spesifikasi menjadi bagian dari identitas, bukan pekerjaan administratif di luar desain. Pada SBS, prinsipnya diterjemahkan ke indeks, draft, token dan routing yang benar-benar bekerja.

**Tidak diambil:** logo stencil, letterform, warna hijau OMOS, tipografi custom, gambar, susunan halaman atau artwork. URL gambar utama memberi HTTP 403; gambar tersebut tidak dilihat dan tidak dijadikan bukti inspeksi visual. Ini sumber konseptual dari artikelnya, bukan klaim telah menguji website atau motion-nya.

### 2. Camber / Eastern Rodeo & Little Plains — 4 Juli 2025

[Eastern Rodeo and Little Plains blend light and paper in Camber’s healthcare software rebrand](https://the-brandidentity.com/project/eastern-rodeo-and-little-plains-blend-light-and-paper-in-cambers-healthcare-software-rebrand)

Artikel lengkap dibaca. Relevansinya: software tidak harus mengambil tampilan SaaS yang sama; karakter alat kerja dan stationery dapat membantu menjelaskan fungsi. Pada SBS, dossier dan dispatch disambungkan sebagai alur, bukan dekorasi yang tidak punya perilaku.

**Tidak diambil:** logo, FF Schulbuch, palet, soft glows, layout atau tekstur. Gambar utama HTTP 403, sehingga tidak ada klaim inspeksi gambarnya. Warna dan font SBS sudah ada sebelum riset ini.

### 3. MARKÉTIKA / Brief form — referensi 2022

[Brief form](https://www.awwwards.com/inspiration/brief-form-marketika)

Halaman dibaca dan **screenshot brief yang benar** (`62768b8a25871516660651.png`) diunduh serta dibuka. Thumbnail desktop lain pada halaman adalah hero, bukan form; tidak dipakai sebagai bukti form. Studi melihat pengelompokan pertanyaan dan hirarki, bukan menjiplak tata letak modal.

**Tidak diambil:** segitiga wireframe, mint glow, logo, pilihan budget, copy, susunan modal atau tombol lingkaran. SBS bukan lead-capture agency dan tidak meminta kontak untuk mengirim data.

### 4. REBOOT / brief — referensi 2023

[brief](https://www.awwwards.com/inspiration/brief-reboot-studio)

Halaman dibaca dan screenshot brief yang benar (`64eb6fcb44e09910516456.png`) dibuka. Screenshot desktop lain adalah hero. Natural-language form menarik untuk inquiry pendek, tetapi sengaja **tidak** diterapkan ke lima HEX, lisensi, budget dan consent SBS: terlalu banyak keputusan penting akan tersembunyi di kalimat isian.

**Tidak diambil:** framing, giant headline, kalimat isian, warna, motif pinggir, logo atau tombol kirim. Rancangan SBS tetap berlabel jelas dan tidak memiliki tombol yang mengirim ke server.

### 5. GOV.UK Design System / Check answers

[Check answers](https://design-system.service.gov.uk/patterns/check-answers/)

Panduan dibaca hingga bagian cara kerja, perubahan jawaban dan jawaban kosong. Prinsip yang dipakai: biarkan pengguna memeriksa ringkasan, kembali mengubah isian, dan bedakan input dari tindakan konfirmasi.

**Penerapan SBS sendiri:** identity proof, tombol Ubah yang menuju field sebenarnya, data tidak hilang saat berpindah tab, draft dibatalkan saat isian berubah. Proof adalah **ringkasan parsial**, bukan pengganti peninjauan seluruh JSON/brief oleh pengguna dan agent. Ini bukan salinan styling pemerintah, bukan klaim hasil usability testing SBS, dan bukan persetujuan otomatis.

Screenshot riset disimpan privat, tidak dibundel ke HTML atau ZIP. Tidak ada third-party component, kode, logo, gambar, font baru atau template situs riset yang disalin/diinstal.

## Perubahan section 03

- Header lockup `BRAND / file.` dan editorial lead baru; folder tab, meta bar, rail, bidang input dan footer dossier didesain ulang.
- Tiga panel nyata dengan `role=tablist/tab/tabpanel`, relasi `aria-controls/labelledby`, roving focus, Home/End dan tombol panah. Orientasi mengikuti viewport. Data tidak direset oleh navigasi.
- Identitas memakai susunan dua kolom yang menjadi satu di ponsel; contoh fiktif tetap tidak mencentang izin.
- Lembar visual menonjolkan primary, empat token pendamping, kontras, elemen khas, mood, larangan, type study dan consent font.
- Lembar voice memisahkan karakter/copy dari permission sheet. Budget 0 tetap berarti tidak mengizinkan biaya API; tidak ada grant produksi otomatis.
- Proof mengikuti nama/bidang/route/voice/memory dan lima HEX. Teks input dipasang dengan `textContent`, bukan `innerHTML`.
- Preview tipe jelas berlabel **BUKAN DESAIN LOGO**. Background/text baru diterapkan bersama setelah keduanya berupa HEX valid. Kombinasi kontras rendah tetap ditandai di luar bidang simulasi dan diblokir saat membuat kandidat.
- Token kosong abu-abu, route tidak memilih warna, preview tidak memberi approval. Checkbox konfirmasi warna dibatalkan bila HEX/picker diedit.
- Output JSON pindah ke drawer lebar penuh di bawah dossier. Tombol salin/unduh, status draft dan petunjuk keterbatasan viewer dirancang ulang. Tidak ada penulisan vault dari browser.
- Bank pertanyaan berubah menjadi conversation index dengan jumlah aktual dari resource skill; native details dan daftar tetap dapat digunakan tanpa animasi.

## Perubahan section 04

- Header, stamp tipografis asli SBS, paper dispatch label, spine, alamat agent, step rail, command sheet, receipt dan catatan bawah semuanya baru. Shell Mac/traffic-light lama dihapus.
- Target yang dipilih mengubah flag instalasi. `Ketiganya` memakai tiga flag; satu agent hanya memakai flag agent itu. Target bertahan ketika tahap diganti.
- Perintah dipecah pada batas argumen agar backslash tidak terdampar pada baris visual sendiri di 320px. Copy membaca isi perintah yang benar, bukan preset lama.
- Contoh multiline adalah sintaks shell macOS/Linux. Untuk PowerShell/CMD, petunjuk menyatakan untuk menggabungkan ke satu baris tanpa backslash pemisah dan merujuk `INSTALL.md`.
- Doctor memeriksa runtime dari source lengkap; filter agent tidak mengubah command ini dan hasilnya tidak disajikan sebagai bukti instalasi host.
- Tahap percakapan jelas bukan shell command; pesan mempertahankan primary/Q&A/memory/pilot dan larangan batch sebelum approval.
- Copy feedback mempertahankan SVG. Perubahan tahap membatalkan feedback label yang sudah kedaluwarsa; fallback memilih teks aktual jika clipboard ditolak.
- Receipt tidak mengaku installed. Tidak ada download skill otomatis, eksekusi shell, pesan agent, koneksi model, impor brand atau request jaringan.
- Status kandidat yang siap hanya berarti JSON sudah dibuat di tab ini, bukan diimpor atau disetujui.

## Yang dipertahankan

Galeri, layout/byte kedua pilot, palet board/modal, hero, native process stack dan implementasi footer partikel SBS tidak dirancang ulang untuk permintaan ini. Hanya label versi footer dan isi accordion riset yang ikut diperbarui. Seluruh 52 file portable skill sama dengan release UI 2.1, termasuk NOTICE. Tidak ada paid image call, feed, style approval, final approval atau publikasi remote.

## Sumber dan pengujian

- `site/brand-form.html`, `site/brand-form.js`: dossier, input dan output.
- `site/desk.css`: CSS mandiri section 03/04, tersemat oleh compiler; CSS komponen lama dibersihkan dari `site/site.css`.
- `site/index.template.html`, `site/site.js`: dispatch, pilihan agent dan konteks instruksi.
- `tools/build_guide.py`: modul CSS dan bank indeks; tetap Python standard library, deterministik dan tanpa fetch build-time.
- `tests/test_guide_builder.py`, `tests/test_guide.cjs`: regresi build, input, copy, keyboard, responsif, sandbox dan fitur lama.

Hasil teknis teramati dan keterbatasan: [TEST-REPORT.md](TEST-REPORT.md). **Lolos tes bukan persetujuan estetika pengguna atau sertifikasi WCAG/semua browser.**
