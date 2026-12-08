# 04 · Tool strategy, photo prompt, dan pipeline produksi

## Pemisahan tanggung jawab

| Kebutuhan | Tool utama | Fallback jujur |
|---|---|---|
| Memahami screenshot/foto | Vision milik host + file reader | Minta pengguna mendeskripsikan; jangan mengaku melihat |
| Q&A | Dialog / structured question tool host | Teks dengan pilihan dan jawaban bebas |
| Memory brand | JSON lokal tervalidasi + CLI Python | Candidate JSON dalam chat, tidak persisten |
| Warna kandidat | Pillow quantization `palette` | Pengguna memberi HEX; tidak menebak nilai presisi dari layar |
| Foto baru/edit | Native image tool host atau adapter OpenAI Image API | Aset pengguna/stock berizin, atau prompt pack belum dirender |
| Teks/logo/layout | Pillow + fontTools + self-contained SVG | Compositor lain yang benar-benar tersedia |
| QA | Pemeriksaan file + vision/manusia | Checklist manusia; status visual tetap pending |
| OCR independen | Tesseract/tool OCR opsional | Source-text comparison saja, sebut bukan OCR |
| Distribusi skill | Vercel Skills CLI | Salin folder skill sesuai dokumentasi host |
| Publish | Tidak diimplementasikan | Export lalu upload manual dengan persetujuan terpisah |

Agent Skills adalah instruksi portable; Vercel Skills adalah installer/distributor. Keduanya bukan model pembuat gambar atau penyedia API. Instalasi tidak memberikan akses ke tool DeepArena, Claude, OpenAI, Gemini, browser, Figma, atau akun Instagram.

## Runtime dan arsitektur yang dipilih

- Python 3.10+; `jsonschema` untuk kontrak data, `Pillow` untuk raster/crop/preview, `fontTools` untuk validasi karakter.
- Standard library untuk filesystem, hashing, locks, JSON, ZIP, dan HTTPS. Tidak perlu backend/server untuk penggunaan lokal.
- State machine dan human gates lebih sesuai daripada graph framework berat untuk workflow linear dengan beberapa revisi.
- LangGraph/queue/database dapat ditambahkan saat perlu worker, resume distributed, concurrency, atau approval dashboard. Tidak menjadi syarat menjalankan skill dasar.
- Roles dipisah logis, bukan mengharuskan beberapa model berbayar berjalan sekaligus.

## Photo prompt contract

Gunakan struktur ini, isi dari brand dan direction yang sudah disetujui:

```text
ASSET TYPE: one standalone editorial photograph, not a finished post.
SUBJECT: [objek/orang berizin; produk yang dikunci].
SCENE: [konteks yang mendukung pesan, bukan properti asal ramai].
COMPOSITION: [subjek di kanan/kiri, focal point, negative space untuk teks].
LIGHT: [arah, kekerasan, temperatur, rentang bayangan].
CAMERA FEEL: [editorial 35mm/50mm feel; bukan klaim metadata kamera asli].
MATERIAL/REALISM: [material nyata, detail alami, anatomi masuk akal].
TREATMENT: [mood, grain ringan, warna sesuai route; bukan menuntut HEX presisi di foto].
LOCKS: [identitas/produk/kemasan yang tidak boleh berubah].
EXCLUSIONS: no added text, logos, watermark, random letters, UI, extra limbs.
OUTPUT: one portrait image; never a contact sheet or multi-panel post.
```

HEX presisi diterapkan compositor pada bidang dan teks, bukan dijanjikan oleh model gambar. “No text” mengurangi risiko huruf acak tetapi tetap perlu diperiksa visual. Seed/reproducibility lintas provider tidak dijamin. Simpan model, prompt hash, input references hash, dan output hash bila tersedia.

## Native image tools

1. Periksa bahwa tool memang ada, mendukung generate/edit, dan path hasil bisa dibaca.
2. Pastikan copy dan direction sudah disetujui.
3. Catat reservation dengan `job reserve-generation --kind native`. Jika biaya tidak diketahui, jelaskan ketidakpastian dan minta persetujuan; jangan menyatakan USD 0 bila ada biaya yang tidak diketahui.
4. Patuhi UI/policy tool host terkait pilihan gambar, preview, dan edit. Satu aset standalone per generasi kecuali host menyediakan batch output terpisah.
5. Baca hasil, catat sukses/gagal dengan `job finish-generation`, impor sebagai asset dengan provenance, lalu attach ke post. Satu native invocation yang menampilkan dua kandidat tetap satu reservation **call**, tetapi perhitungkan biaya dua output bila provider menagih per output.
6. Ledger native adalah disiplin agent; runtime tidak dapat mencegah agent memanggil tool di luar CLI. Jangan menjadikannya kontrol billing absolut.

## Adapter API yang benar-benar disertakan

**OpenAI Image API, REST**: text-to-image `/v1/images/generations` dan reference-photo edits `/v1/images/edits`, `n=1`, b64 output. Tidak ada retry otomatis dan tidak mengunduh URL provider sembarang. Model tidak di-hardcode: isi `OPENAI_IMAGE_MODEL` atau `--model` sesuai akses akun dan docs saat pemakaian.

Prasyarat: API key di environment, akun/model aktif, izin biaya, estimasi per call, budget job, dan izin kirim aset bila edit. Jangan menganggap langganan aplikasi chat mencakup API billing. Nilai pricing harus dicek pengguna; runtime **tidak menghitung tagihan provider**.

Model/API dapat mengubah parameter ukuran/quality/format. Jika menerima HTTP error, berhenti; tampilkan pesan yang aman tanpa key. Jangan silently downgrade model atau mengulang request yang mungkin sudah ditagih. Estimasi disimpan sebelum network; timeout/gagal tetap menghabiskan attempt dan reserved estimate.

**Batas verifikasi:** adapter diuji dengan mocked HTTP contracts, bukan live API berbayar. Dukungan model tertentu harus smoke-test oleh pemilik akun. Gemini, Flux, Replicate, Figma, Canva, dan scheduler bukan adapter yang sudah diimplementasikan; agent boleh memakainya hanya jika tool/integrasi nyata tersedia.

## Produk dan identitas yang harus persis

Generasi/edits tidak menjamin bentuk logo, label produk, wajah, jumlah komponen, atau material persis. Untuk fidelity tinggi:
- gunakan foto produk asli/berizin sebagai layer; hindari meregenerasi produk;
- generate background terpisah, lakukan compositing terkontrol bila tool tersedia;
- gunakan logo asli tanpa menggambar ulang;
- tinjau packaging, tulisan, warna produk, serta consent setelah edit;
- jika tool background removal/masking tidak tersedia, jelaskan keterbatasannya—runtime ini tidak menyediakan segmentasi produk otomatis.

## Mengapa teks dipisahkan

Image model berguna untuk foto/scene; font renderer lebih deterministik untuk ejaan, line break, CTA, dan brand colors. Runtime menghasilkan PNG/JPEG dan SVG dengan teks serta font tersemat. SVG tetap memerlukan pengujian di editor tujuan; sebagian editor mengabaikan embedded fonts dan perlu font lokal. SVG bukan file Figma/PPT/PSD ber-layer native.
