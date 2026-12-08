# v2 · Dua style pilot + delapan studi landing, belum approval feed

| Profil | Gambar aktual | Status |
|---|---|---|
| Bold / Neon | [calibration/bold-neon/p01.jpg](calibration/bold-neon/p01.jpg) | STYLE_PROBE_READY · user approval pending |
| Warm / Editorial | [calibration/warm-editorial/p01.jpg](calibration/warm-editorial/p01.jpg) | STYLE_PROBE_READY · user approval pending |

Masing-masing **1080×1440**, tersusun dari foto orisinal buatan AI + typography/layout lokal. Folder tiap pilot memuat PNG master, JPEG, SVG dengan teks/font tersemat, layout JSON, manifest dan preview. Satu pilot belum membuktikan ritme seluruh feed.

Brand REKA, orang di foto dan semua approval setup adalah fiktif. File ini bukan portofolio atau campaign pengguna yang sudah disetujui. Tidak ada approval style/final palsu atau export produksi final. A dan B adalah dua profil yang terpisah, bukan warna campuran. Palet demo tidak otomatis berlaku bagi brand pengguna.

## Arsip landing 2.3 · delapan tambahan yang diminta

Empat karya tambahan per keluarga, masing-masing foto baru + poster lengkap, tersedia di [landing-studies/README.md](landing-studies/README.md). Bersama dua pilot di atas ada **10 karya**, seluruhnya dapat dicapai di hero dan Study Room. Foto sumber, PNG/JPEG/SVG editable dan layout JSON disertakan dalam paket lengkap.

Studi tambahan berada di folder terpisah: **bukan p02–p05 yang diam-diam ditandai sebagai batch runtime atau approval pengguna**. Tidak ada vault baru atau approval style/final dari permintaan studi ini.

## Reproduksi pilot runtime tanpa generasi baru

Dengan Python dan requirements runtime terpasang:

```bash
python examples/demo_run.py --vault /path/baru/demo-vault
# Untuk developer yang sengaja memperbarui file contoh di repo:
python examples/demo_run.py --vault /path/baru/lainnya --copy-previews
```

Script menolak overwrite brand demo yang sudah ada. Ia menyiapkan dua brand/job dengan persetujuan **DEMO FIXTURE — NOT USER APPROVAL**, attach satu foto per job, render **p01 saja**, lalu berhenti sebelum style approval. p02 adalah rencana pendamping type-led, belum diproduksi sebagai batch. Tidak ada call image API baru, tidak memerlukan API key.

`profiles/<family>/` adalah fixture brand/brief/direction/copy. `assets/` adalah dua photographic layers AI, bukan screenshot referensi asli. Baca `NOTICE.md` untuk provenance, identitas fiktif dan batas penggunaan.

Untuk pekerjaan nyata, isi brand dari Q&A dan consent aktual. Setelah pilot diterima, barulah buat variasi foto/komposisi, jalankan QA seluruh batch dan minta final approval. Jangan memakai catatan fixture sebagai bukti persetujuan pengguna.
