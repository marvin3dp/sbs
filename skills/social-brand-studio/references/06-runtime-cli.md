# 06 · Runtime CLI dan penggunaan konkret

Semua path di bawah adalah contoh. Ganti `SKILL_DIR` dengan lokasi skill hasil instalasi. Jalankan dari proyek pengguna. Semua command mengeluarkan JSON; kegagalan return code 2 dan pesan ke stderr. Python 3.10+; tidak ada layanan server yang harus berjalan.

## Setup

```bash
python -m venv .venv
# Linux/macOS; Windows gunakan .venv\Scripts\python.exe
PY="$PWD/.venv/bin/python"
SKILL_DIR="/absolute/path/to/social-brand-studio"
VAULT="$PWD/brand-vault"
"$PY" -m pip install -r "$SKILL_DIR/requirements.txt"
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" doctor
```

Untuk versi persis yang diuji, gunakan `requirements-lock.txt`; versi binary wheels mungkin bergantung OS/Python. Gunakan environment terisolasi. `requirements.txt` memberi rentang kompatibel, bukan janji semua versi sudah diuji.

## Templates dan Q&A

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" questions --scope brand
"$PY" "$SKILL_DIR/scripts/studio.py" questions --scope job
"$PY" "$SKILL_DIR/scripts/studio.py" template brand --out brand-candidate.json
"$PY" "$SKILL_DIR/scripts/studio.py" template brief --out brief.json
"$PY" "$SKILL_DIR/scripts/studio.py" template direction --out direction.json
"$PY" "$SKILL_DIR/scripts/studio.py" template copy --out copy.json
"$PY" "$SKILL_DIR/scripts/studio.py" template review --out review.json
"$PY" "$SKILL_DIR/scripts/studio.py" palette --file logo-berizin.png --colors 5
"$PY" "$SKILL_DIR/scripts/studio.py" contrast --foreground '#17251D' --background '#F3EFE5'
```

`template` tidak menimpa file yang ada. Isi kandidat melalui dialog atau editor. Nilai null/placeholder belum boleh disetujui. CLI tidak menggantikan Q&A agent.

## Brand create, show, approve, update

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" brand list
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" brand create --brand brand-anda --file brand-candidate.json
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" brand show --brand brand-anda
# Jalankan hanya SETELAH persetujuan pengguna yang sungguh terjadi:
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" brand approve --brand brand-anda \
  --by 'pemilik-brand' --evidence 'Ringkasan persetujuan aktual pengguna atas profil ini.'
# Perubahan permanen menjadi revisi draft baru, bukan overwrite history:
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" brand update --brand brand-anda \
  --file brand-candidate-v2.json --reason 'Perubahan permanen yang diminta pengguna'
```

`brand-candidate.json` adalah profile saja, bukan hasil wrapper dari `brand show`. `memory.consent=true` harus berdasarkan izin, bukan demi melewati validator. `--by`/`--evidence` adalah catatan audit; command tidak mengautentikasi siapa manusia yang menjawab.

Font bawaan: `bundled:impact` (Anton), `bundled:ui` (Geist), `bundled:serif` (Instrument Serif Italic), `bundled:slab` (Arvo Bold), `bundled:script` (Kaushan Script), `bundled:brush` (Knewave), `bundled:marker` (Caveat Brush), `bundled:tight` (Inter Tight Bold), `bundled:swiss` (Space Grotesk Bold), `bundled:mono` (Space Mono Bold), `bundled:didone` (Bodoni Moda Bold), `bundled:syne` (Syne ExtraBold), serta token lama `bundled:condensed`/`bundled:sans` (Barlow). Font custom: impor `--kind font`, lalu pakai `asset:<asset-id>`. Untuk logo, impor `--kind logo`, masukkan asset ID ke `visual.logo_asset`, update/approve profile. Runtime menerima raster PNG/JPEG/WEBP dan font TTF/OTF; rasterisasi logo SVG dengan tool tepercaya bila perlu.

## Job, direction, copy, approvals

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job create --brand brand-anda --job campaign-01 --file brief.json
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve --brand brand-anda --job campaign-01 --phase brief --by pemilik-brand --evidence 'Persetujuan aktual atas ringkasan brief.'
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job set --brand brand-anda --job campaign-01 --section direction --file direction.json --reason 'Arah yang dipilih pengguna'
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve --brand brand-anda --job campaign-01 --phase direction --by pemilik-brand --evidence 'Persetujuan aktual atas arah visual terpilih.'
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job set --brand brand-anda --job campaign-01 --section copy --file copy.json --reason 'Copy yang telah diperiksa'
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve --brand brand-anda --job campaign-01 --phase copy --by pemilik-brand --evidence 'Persetujuan aktual headline, CTA, caption, fakta dan alt text.'
```

IDs post harus p01, p02, dst, berurutan dan sama dengan `brief.count`. `emphasis_lines` zero-based pada baris headline eksplisit; gunakan `\n` untuk mengunci line breaks. Semua warna memakai `#RRGGBB`. `copy.posts[].annotation` opsional saat ini hanya didukung `editorial-warm-collage`; masukkan dan setujui teksnya sebelum render. `brief.style_profile` boleh `bold-neon`, `warm-editorial`, `urban-emerald`, `kinetic-run`, `studio-ad`, `swiss-system`, `atelier-plum`, `riso-lilac`, `quiet-luxe`, `organic-form`, `y2k-pop`, `bauhaus-mod`, `custom`, atau null. `brief.is_demo` default false; true hanya untuk demo fiktif, bukan campaign pengguna.

**Override warna hanya satu campaign:** isi `brief.palette_override`, misalnya `{"accent":"#A83D2B"}`. Token yang tidak disebut tetap dari snapshot brand. Ini perlu approval brief, tidak mengubah brand aktif. Isi `null` untuk tanpa override. Pastikan tidak bertentangan dengan locked elements yang disepakati.

## Aset yang disediakan

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" asset add --brand brand-anda --file foto-anda.jpg \
  --kind photo --rights owned --note 'Pernyataan sumber/hak pakai aktual; tanpa secret'
# Simpan asset ID dari output JSON ke ASSET_ID, bukan contoh literal di bawah.
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job attach --brand brand-anda --job campaign-01 --post p01 --asset "$ASSET_ID"
```

Jika orang dapat dikenali, gunakan `--identifiable-people --identity-consent` hanya dengan dasar persetujuan nyata. Import screenshot style reference dengan `--kind reference --rights style-only`; aset ini tidak boleh menjadi foto final atau reference edit ke API.

## Generasi API opsional

Atur secret lewat environment/secret manager yang aman. CLI **tidak memuat `.env` otomatis**. Jangan tempel key di chat, command history publik, profile, atau repo. Nama model harus diverifikasi terhadap akun/provider saat pemakaian; tidak ada model default tersembunyi.

```bash
# OPENAI_API_KEY diinjeksi secara aman di environment, tanpa dicetak.
# OPENAI_IMAGE_MODEL berisi model image yang tersedia untuk akun Anda.
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" generate \
  --brand brand-anda --job campaign-01 --post p01 --prompt-file photo-prompt.txt \
  --estimated-usd "$USER_APPROVED_ESTIMATE" --note 'Izin generasi aktual + estimasi yang disetujui' --confirm-call
# Untuk edit foto berizin, tambahkan:
# --ref-asset "$ASSET_ID" --allow-upload
```

Brief harus `asset_mode: generated|mixed`, budget cukup, dan copy approved. `--size auto` default; `--quality` opsional mengikuti model. Maksimal 3 input photo di adapter. `--allow-upload` adalah catatan bahwa izin sudah diperoleh, bukan jendela consent otomatis.

Satu call dihitung sebelum network; tidak ada retry. Actual billing di dashboard provider tetap sumber kebenaran. Jika HTTP error atau timeout, jangan mengulang otomatis. Adapter memakai URL resmi tetap, `n=1`, dan b64 output. Tidak ada adapter Gemini/Flux/Canva/Figma bawaan.

## Native image tool milik agent

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job reserve-generation \
  --brand brand-anda --job campaign-01 --post p01 --kind native --estimated-usd "$APPROVED_ESTIMATE" \
  --note 'Persetujuan aktual menggunakan tool gambar host' --confirm-call
# Panggil tool host satu kali. Catat call ID yang dikembalikan reservation.
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job finish-generation \
  --brand brand-anda --job campaign-01 --call "$CALL_ID" --success --detail 'Hasil sudah dibaca dan disimpan'
# Jika gagal, hilangkan --success. Impor hasil dengan --rights ai-generated, lalu attach.
```

Biaya 0 hanya bila memang diketahui tidak menambah tagihan; bila tidak diketahui minta bound estimasi konservatif. Ledger bukan pengawas native tool yang dipanggil di luar CLI.

## Style pilot sebelum batch (wajib untuk count>1)

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job render --brand brand-anda --job campaign-01 --post p01
# Tampilkan probes/.../p01.jpg, preview 360px, dan bandingkan referensinya.
# Lakukan hanya setelah pengguna MENYETUJUI gambar pilot yang benar-benar dilihat:
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve --brand brand-anda --job campaign-01 \
  --phase style --by pemilik-brand --evidence 'Persetujuan aktual atas versi pilot yang ditampilkan.'
```

Full render dan generasi post non-pilot ditahan sampai style approved. Sebelum ada pilot, post pertama adalah calon pilot generasi. Reservation multi-post wajib `--post`. `--post` pada render berarti satu style probe di `probes/`, bukan batch/final. Pilot baru/input pilot berubah membatalkan approval; penambahan aset post lain tidak. Baca [09-style-calibration.md](09-style-calibration.md).

## Render, QA, review, approval final, export

```bash
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job render --brand brand-anda --job campaign-01
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" qa run --brand brand-anda --job campaign-01
# BUKA GAMBAR AKTUAL. Isi review.json dengan observasi, bukan default pass.
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" qa review --brand brand-anda --job campaign-01 \
  --file review.json --by reviewer --evidence 'Review aktual file dan preview yang disebutkan.'
# Minta pengguna melihat hasil, lalu catat persetujuannya:
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job approve --brand brand-anda --job campaign-01 \
  --phase final --by pemilik-brand --evidence 'Persetujuan aktual atas versi gambar yang ditampilkan.'
"$PY" "$SKILL_DIR/scripts/studio.py" --vault "$VAULT" job export --brand brand-anda --job campaign-01
```

Export hanya meloloskan file yang dikenal, dengan delivery manifest, bukan semua isi folder. Arsip mengandung sumber/metadata internal; untuk posting publik pilih JPEG/PNG dan caption/alt text saja. Tidak ada command publish.

## Demo dan test dari repo lengkap

```bash
python examples/demo_run.py --vault /path/baru/demo-vault
python -m unittest discover -s tests -v
```

Demo v2 membuat dua profile/job terpisah dan hanya satu pilot per profil. Persetujuan brand/brief/direction/copy adalah **fixture fiktif**, bukan persetujuan pengguna. Berhenti di STYLE_PROBE_READY; style approval, batch, review final dan export tidak dijalankan. Tidak memakai API key atau panggilan generasi baru.
