<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/sbs-lockup-dark.svg">
  <img alt="SBS — Social Brand Studio" src="assets/brand/sbs-lockup-light.svg" width="360">
</picture>

# Brand dulu. Selalu.

**Agent Skill portabel untuk konten sosial yang punya sudut pandang.**

SBS memberi agent Anda alur kreatif lengkap: memahami referensi, mengajukan pertanyaan yang tepat, mengingat brand yang disetujui, menyusun arah visual, mengomposisikan karya, lalu meninjaunya sebelum ekspor. Bukan satu template untuk semua brand. Bukan bot posting otomatis.

[English](README.md) · **Bahasa Indonesia**

[Jelajahi studio](https://marvin3dp.github.io/sbs/id/) · [Buka panduan offline](MULAI-DI-SINI.html) · [Instalasi](INSTALL.md#bahasa-indonesia) · [Alur kerja](docs/WORKFLOW.id-ID.md) · [Dokumentasi](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/cover-id-ID-dark.jpg">
  <img alt="Brand dulu, selalu: sampul editorial SBS dengan tiga poster konsep REKA fiktif, menampilkan keluarga neon dan editorial hangat yang terpisah." src="assets/readme/cover-id-ID-light.jpg" width="1600">
</picture>

## Mulai dari agent Anda

Installer Vercel Skills membutuhkan Node.js **22.20+**. Tinjau isi skill dan konfirmasikan tujuan instalasi ketika diminta.

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio
```

Atau pilih Claude Code, Codex, dan Cursor secara eksplisit:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

Lalu mulai percakapan:

```text
Gunakan social-brand-studio. Tanyakan dahulu apakah ini brand baru atau
tersimpan. Tanyakan primary HEX, audiens, tujuan, aset berizin, dan izin
memory saya. Baca referensi sebagai sistem: type, crop, densitas, palet,
dan gesture. Pisahkan arah visual berbeda ke profil terpisah. Tampilkan
satu pilot aktual per profil; jangan mulai batch sebelum saya menerima gambarnya.
```

Instalasi menambahkan instruksi dan resource bawaan—bukan vision, generator gambar, akses filesystem, kredit API, atau izin publikasi. Claude Code berbeda dari aplikasi web/chat Claude. Untuk host tanpa dukungan Agent Skills, gunakan [MASTER-PROMPT.md](MASTER-PROMPT.id-ID.md) dan nyatakan tool yang benar-benar tersedia. [Panduan instalasi lengkap →](INSTALL.md#bahasa-indonesia)

## Satu alur. Brand tetap berbeda.

| Tahap | Yang dikerjakan SBS |
|---|---|
| **Tanya** | Discovery adaptif dari bank 26 pertanyaan, biasanya 3–4 per giliran. Warna utama dan detail brand yang relevan ditanyakan sebelum produksi. |
| **Ingat** | Profil, aset, riwayat, revisi, dan snapshot job terpisah. Hanya jawaban yang semestinya disetujui menjadi memory brand. Pengecualian campaign tetap di campaign. |
| **Arahkan** | Baca referensi sebagai prinsip visual; susun brief, art direction, copy, crop, tipografi, dan komposisi—bukan sekadar prompt gambar. |
| **Buat** | Komposisikan pilot nyata dari aset berizin atau tool gambar yang tersedia; siapkan rencana, caption, alt text, dan preview. |
| **Tinjau** | Gerbang brand → brief → direction → copy → **pilot gaya aktual** → batch → QA → final. Perubahan input membatalkan approval terkait. |
| **Ekspor** | PNG/JPEG, SVG dengan teks editable, layout JSON, preview, caption/alt, serta ZIP yang menunggu approval final. Tanpa publikasi sosial otomatis. |

Grammar layout bawaan mencakup **dua belas keluarga visual editorial** (portrait **3:4 / 4:5**) ditambah empat layout dasar yang juga mendukung square/story. Komposisi custom yang kompleks membutuhkan tool atau ekstensi yang sesuai.

[Baca alur kerja lengkap →](docs/WORKFLOW.id-ID.md) · [CLI runtime →](skills/social-brand-studio/references/06-runtime-cli.md)

## Dua belas keluarga visual. Enam puluh studi konsep.

Dua belas keluarga visual terpisah—bukan palet bawaan yang dicampur: **Bold / Neon**, **Warm / Editorial**, **Urban / Emerald**, **Kinetic / Run**, **Studio / Ad**, **Swiss / System**, **Atelier / Plum**, **Riso / Lilac**, **Quiet / Luxe**, **Organic / Form**, **Y2K / Digital Pop**, dan **Bauhaus / Mod**.

<img src="assets/readme/study-index.jpg" alt="Enam puluh studi REKA fiktif dalam dua belas keluarga visual: Bold–Neon, Warm–Editorial, Urban–Emerald, Kinetic–Run, Studio–Ad, Swiss–System, Atelier–Plum, Riso–Lilac, Quiet–Luxe, Organic–Form, Y2K–Digital Pop, dan Bauhaus–Mod, masing-masing lima karya berbeda." width="1600">

Isinya **dua pilot runtime yang dipertahankan ditambah lima puluh delapan studi landing**. REKA dan figur dewasa pada foto bersifat fiktif; fotonya dihasilkan AI. Ini bukan karya pesanan klien, campaign yang disetujui, atau bukti approval estetika. Teks dalam poster dipertahankan dalam bahasa aslinya; website menerjemahkan deskripsi dan alt text di sekelilingnya. Unggahan referensi mood tidak didistribusikan.

[File studi dan provenance →](examples/landing-studies/README.md) · [Hak dan batasan →](NOTICE.md)

## Brand Anda, sebelum produksi

Landing juga berfungsi sebagai meja briefing lokal:

- **Brand File:** tiga panel input, live identity proof, lima HEX eksplisit, pemeriksaan kontras, konfirmasi lisensi font, dan izin memory terpisah.
- **Studio Dispatch:** empat target agent dan tiga mode instruksi; halaman hanya menampilkan perintah, tidak menjalankannya.
- **Dua bahasa:** Inggris di [`/sbs/`](https://marvin3dp.github.io/sbs/), Indonesia di [`/sbs/id/`](https://marvin3dp.github.io/sbs/id/). Ganti bahasa secara eksplisit tanpa kehilangan isian, persetujuan, kandidat JSON, target agent, atau karya terpilih.
- **Portabel sejak awal:** [MULAI-DI-SINI.html](MULAI-DI-SINI.html) berjalan sebagai satu file offline mandiri. File tersebut tidak memakai analytics, cookie, browser storage, pengiriman form otomatis, atau aset runtime jarak jauh.

JSON yang disalin/diunduh adalah **kandidat yang belum disetujui**. Membuka galeri, memilih arah visual, mengganti bahasa, atau memilih agent tidak menyetujui palet, menyimpan memory, mengimpor brand, mengizinkan provider, atau memulai produksi.

## Jalankan toolkit lokal

Renderer/validator bawaan yang opsional membutuhkan Python **3.10+**. Dari checkout source:

```bash
python -m venv .venv
# Windows: gunakan .venv\Scripts\python.exe, bukan .venv/bin/python
.venv/bin/python -m pip install -r skills/social-brand-studio/requirements.txt
.venv/bin/python skills/social-brand-studio/scripts/studio.py \
  --vault ./brand-vault doctor
.venv/bin/python examples/demo_run.py --vault ./demo-vault
```

Demo memakai fixture persetujuan fiktif untuk setup dan berhenti di `STYLE_PROBE_READY`. Demo tidak mengarang approval gaya/final dari manusia, mengirim generasi berbayar, atau menghasilkan batch yang disetujui. Simpan vault brand nyata di luar repositori ini.

## Mengembangkan SBS

Skill tetap portabel secara mandiri; landing tidak membutuhkan framework frontend atau runtime Node.

```bash
# Kompilasi HTML mandiri dan situs Pages statis dalam bahasa Inggris/Indonesia
python tools/build_guide.py
python tools/build_site.py
python tools/preview_site.py --port 8000
# Buka http://localhost:8000/sbs/
```

Tes, generasi media, struktur source, dan aturan kontribusi tersedia di [CONTRIBUTING.md](CONTRIBUTING.md). Pengaturan Pages, SEO multibahasa, dan publikasi aman dijelaskan di [Publikasi](docs/PUBLISHING.id-ID.md). Artifact Pages hanya memuat daftar file publik yang eksplisit—bukan vault atau seluruh repositori.

## Batasan yang jelas

- Tes yang lulus **bukan approval estetika**. Tampilkan pilot aktual dan minta tinjauan manusia.
- Catatan approval lokal adalah audit alur kerja, bukan autentikasi manusia atau sandbox bagi semua tool host.
- Akses generasi gambar, pilihan model, izin upload, dan billing harus diperiksa pada host yang dipakai. Adapter API opsional diuji dengan mock, bukan disertifikasi memakai akun berbayar; ledger estimasi bukan pembatas belanja tingkat akun.
- Tidak ada OCR raster bawaan, segmentasi otomatis, keluaran native Figma/PSD/video, cloud tenancy, retensi otomatis, scheduler, analytics, atau posting sosial.
- Periksa lisensi, ketentuan gambar generatif, hak kemiripan, dan risiko merek sebelum penggunaan komersial.

---

Dibuat oleh **[Marvin Edi Pratama](https://github.com/marvin3dp)**. Runtime **2.0.0** · landing bilingual **2.4.0**.

Kode dan instruksi: [MIT](LICENSE). Font bawaan: lisensi SIL OFL masing-masing. Lihat [NOTICE.md](NOTICE.md) untuk provenance media dan batasan. Proyek independen; tidak menyiratkan dukungan provider.
