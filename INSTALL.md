# Install SBS / Instalasi SBS

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

## English

### 1. Install through Vercel Skills

Use Node.js **22.20+** and run this from your agent project:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio
```

Let the installer ask for agents, or choose them explicitly:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

`--copy` copies the skill instead of linking to its source; `-g` requests a global install. Review the target paths and safety warnings. Do not use `--bypass-audit` just to silence a warning. Installer paths depend on the agent/version; not every host uses `.claude/skills/`.

To inspect discovery first:

```bash
npx skills add marvin3dp/sbs --list
npx skills list
```

The repository is https://github.com/marvin3dp/sbs. Public cloning does not require a token. Never paste a PAT, password, private SSH key, or client credential into chat or a remote URL.

### 2. Or install a local checkout

```bash
git clone https://github.com/marvin3dp/sbs.git
npx skills add /absolute/path/to/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

Keep actual brand vaults and client assets outside the source/installed skill. The whole `skills/social-brand-studio/` directory is portable; its renderer does not depend on the repository root.

### 3. Enable the optional local renderer

Instructions alone do not provision tools. To use the bundled renderer and validator, install Python **3.10+** dependencies with the same interpreter you will run:

```bash
python -m venv .venv
# Windows interpreter: .venv\Scripts\python.exe
.venv/bin/python -m pip install -r /absolute/path/to/skill/requirements.txt
.venv/bin/python /absolute/path/to/skill/scripts/studio.py \
  --vault /absolute/path/to/brand-vault doctor
```

`requirements-lock.txt` provides the previously tested runtime pins; `requirements.txt` provides supported ranges. The web/offline landing needs neither Python nor Node to open.

A native image tool depends on the host. The optional API adapter requires explicit provider/model configuration and credentials in a secure environment. No `.env` is automatically loaded, no model access is granted by installation, and paid generation is not part of the default demo.

### 4. Start the conversation

Ask the agent to use `social-brand-studio`, identify a new/saved brand, and ask for primary HEX, brand context, cleared assets, and memory consent **before production**. Review one actual pilot per profile before any batch. The landing form only creates an unapproved JSON candidate; importing/saving it is a separate, explicit action.

For Claude web/chat or another host without Agent Skills support, use [MASTER-PROMPT.md](MASTER-PROMPT.md). State honestly whether the host can read files, inspect references, generate images, render, or export.

### Troubleshooting

| Problem | Check |
|---|---|
| Skill not found | `skills/social-brand-studio/SKILL.md`, its frontmatter, and installer `--list`. |
| Missing Python module | Activate/use the same virtualenv interpreter used for `pip install`. |
| Resources missing after install | Copy the entire skill directory; run `doctor` from the installed copy. |
| Brand JSON rejected | Use the profile template, not the wrapper returned by `brand show`; check HEX, enums, unknown fields, and memory consent. |
| Approval expired | An input changed. Request the affected human approval again; never edit a fingerprint to bypass it. |
| No generator/model access | Use cleared existing assets or an available native tool; otherwise deliver a prompt pack marked not rendered. |
| Clipboard/download blocked in preview | Copy the visible selected JSON/command manually, or open the downloaded HTML in a local browser. |

Publishing this repository or changing Pages is a maintainer task, not an installation step: [Publishing guide](docs/PUBLISHING.en-US.md).

---

## Bahasa Indonesia

### 1. Pasang melalui Vercel Skills

Gunakan Node.js **22.20+**, lalu jalankan dari proyek agent Anda:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio
```

Biarkan installer menanyakan target agent, atau pilih secara eksplisit:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

`--copy` menyalin skill, bukan menghubungkannya ke source; `-g` meminta pemasangan global. Tinjau lokasi tujuan dan peringatan keamanan. Jangan memakai `--bypass-audit` hanya untuk membungkam peringatan. Path bergantung pada agent/versi; tidak semua host memakai `.claude/skills/`.

Untuk memeriksa discovery lebih dulu:

```bash
npx skills add marvin3dp/sbs --list
npx skills list
```

Repositorinya adalah https://github.com/marvin3dp/sbs. Clone publik tidak membutuhkan token. Jangan menaruh PAT, password, private SSH key, atau kredensial klien di chat maupun URL remote.

### 2. Atau pasang checkout lokal

```bash
git clone https://github.com/marvin3dp/sbs.git
npx skills add /absolute/path/to/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

Simpan vault brand dan aset klien nyata di luar source/skill terpasang. Seluruh direktori `skills/social-brand-studio/` portabel; renderer-nya tidak bergantung pada root repositori.

### 3. Aktifkan renderer lokal opsional

Instruksi saja tidak menyediakan tool. Renderer dan validator bawaan membutuhkan Python **3.10+**; pasang dependensi memakai interpreter yang sama dengan yang akan dijalankan:

```bash
python -m venv .venv
# Interpreter Windows: .venv\Scripts\python.exe
.venv/bin/python -m pip install -r /absolute/path/to/skill/requirements.txt
.venv/bin/python /absolute/path/to/skill/scripts/studio.py \
  --vault /absolute/path/to/brand-vault doctor
```

`requirements-lock.txt` menyediakan pin runtime yang pernah diuji; `requirements.txt` menyediakan rentang versi yang didukung. Membuka landing web/offline tidak membutuhkan Python atau Node.

Tool gambar native mengikuti fasilitas host. Adapter API opsional membutuhkan konfigurasi provider/model yang eksplisit serta credential di environment aman. Tidak ada auto-load `.env`, instalasi tidak memberi akses model, dan demo standar tidak menjalankan generasi berbayar.

### 4. Mulai percakapan

Minta agent memakai `social-brand-studio`, mengenali brand baru/tersimpan, lalu menanyakan primary HEX, konteks brand, aset berizin, dan izin memory **sebelum produksi**. Tinjau satu pilot nyata per profil sebelum batch. Form landing hanya membuat kandidat JSON yang belum disetujui; impor/penyimpanan adalah tindakan eksplisit terpisah.

Untuk Claude web/chat atau host lain tanpa Agent Skills, gunakan [MASTER-PROMPT.md](MASTER-PROMPT.id-ID.md). Nyatakan secara jujur apakah host dapat membaca file, memeriksa referensi, membuat gambar, merender, atau mengekspor.

### Mengatasi masalah

| Masalah | Periksa |
|---|---|
| Skill tidak ditemukan | `skills/social-brand-studio/SKILL.md`, frontmatter, dan `--list` installer. |
| Modul Python hilang | Gunakan interpreter virtualenv yang sama dengan saat `pip install`. |
| Resource hilang setelah instalasi | Salin seluruh direktori skill; jalankan `doctor` dari hasil instalasi. |
| JSON brand ditolak | Gunakan template profil, bukan wrapper `brand show`; periksa HEX, enum, field asing, dan izin memory. |
| Approval kedaluwarsa | Ada input berubah. Minta persetujuan manusia ulang pada tahap terkait; jangan mengedit fingerprint untuk melewati gerbang. |
| Tidak ada akses generator/model | Pakai aset berizin atau native tool yang tersedia; jika tidak, berikan prompt pack berstatus belum dirender. |
| Clipboard/download diblokir preview | Salin JSON/perintah yang terseleksi secara manual atau buka HTML unduhan di browser lokal. |

Publikasi repositori dan pengaturan Pages adalah tugas maintainer, bukan langkah instalasi: [Panduan publikasi](docs/PUBLISHING.id-ID.md).

### Upgrade v1 → v2 / Upgrade note

V2 adds an actual style-calibration gate for jobs with more than one post. Existing batches without pilot proof require a real pilot, visual review, and honest style approval. Existing Barlow tokens remain valid.

V2 menambahkan gerbang kalibrasi gaya aktual untuk job berisi lebih dari satu post. Batch lama tanpa bukti pilot memerlukan pilot nyata, tinjauan visual, dan approval gaya yang jujur. Token Barlow lama tetap valid; instalasi tidak mengganti font/palet brand yang disetujui secara diam-diam.
