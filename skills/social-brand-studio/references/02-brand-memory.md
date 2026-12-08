# 02 · Brand vault, scope keputusan, dan versi

## Layout lokal

```text
<PROJECT>/brand-vault/
└── brands/
    └── <brand-id>/
        ├── brand.json                 # Revisi aktif + profile_hash + approval
        ├── history/
        │   ├── v0001-draft.json
        │   ├── v0001-approved.json
        │   └── v0002-draft.json
        ├── assets/
        │   ├── index.json             # Hak pakai, consent, source, hash
        │   └── asset-<id>.<extension>
        └── jobs/<job-id>/
            ├── job.json               # Snapshot brand + brief/direction/copy
            ├── history/               # Snapshot sebelum revisi section
            ├── prompts/               # Prompt generasi, tanpa secret
            ├── renders/r-<id>/
            └── deliveries/
```

Jangan simpan data ini di `skills/social-brand-studio/`, `.claude/skills/`, atau `.agents/skills/`: updater boleh mengganti file skill. Runtime memakai `--vault`, environment `SBS_VAULT`, atau default `<cwd>/brand-vault` secara berurutan. Selalu tentukan workspace pengguna dengan jelas.

## Tiga tingkat keputusan

1. **Brand invariant:** primary, color tokens, font, voice, logo asli, positioning, larangan, kebijakan klaim/identitas. Berlaku lintas job setelah disetujui.
2. **Job override:** tema campaign, CTA, palet musiman yang diusulkan, variasi foto, jumlah, jadwal. Default tidak mengubah brand.
3. **Revision note:** komentar untuk satu iterasi. Bukan aturan baru hanya karena diterima sekali.

Profil dasar menyimpan primary di `profile.visual.palette.primary`. Data profile yang diimpor tidak berisi wrapper `revision/status/approval`; runtime menambah wrapper itu. Template profile memiliki nilai `null` untuk keputusan yang belum dibuat. Structural validation != kesiapan produksi.

## Siklus perubahan permanen

1. Baca revisi aktif dan tunjukkan diff kecil: field, nilai lama, usulan, alasan, dampak.
2. Tanyakan: “Khusus posting ini atau aturan brand berikutnya?”
3. Jika hanya job, jangan update brand.
4. Jika permanen, impor profile baru melalui `brand update --reason ...`. Status menjadi draft; approval revisi sebelumnya tidak otomatis berlaku.
5. Minta persetujuan eksplisit, lalu `brand approve`.
6. Job lama tetap terikat snapshot revisi lama. Untuk memakai revisi baru, buat job baru dari brief yang disalin dan setujui ulang. Tidak ada fitur rebase otomatis dalam runtime ini.

History draft dan approved menggunakan nama berbeda. Runtime tidak mengubah history revisi lama melalui command normal. Hash mendeteksi perubahan tidak sengaja; **bukan tanda tangan kriptografis** untuk menghadapi pemilik mesin yang bisa mengedit semua file.

## Snapshot dan invalidation

Job menyimpan snapshot brand yang disetujui sehingga warnanya tidak berubah hanya karena brand aktif diperbarui.

| Perubahan | Approval yang harus diulang |
|---|---|
| Brief, format, jumlah, klaim, atau budget | brief → direction → copy → visual/QA/final |
| Arah visual, layout, focal point | direction → copy → visual/QA/final |
| Headline, CTA, caption, alt text | copy → visual/QA/final |
| Binding aset foto | render → QA/review/final; cek alt text lagi |
| Render ulang dengan input sama | QA/review/final, karena file aktual berubah |
| Brand permanen | Approval brand revisi baru; job lama tetap pinned |

Konservatif: perubahan caption/alt text juga membuat render/final perlu diverifikasi ulang. Ini mencegah ZIP final memuat copy yang tidak pernah disetujui.

## Multi-brand dan privasi

- ID brand slug terpisah; selalu sebut ID dan nama saat ganti konteks.
- Asset ID satu brand tidak bisa langsung dipakai brand lain. Bila ingin berbagi, impor ulang dengan izin dan provenance yang relevan.
- Jangan salin feedback pelanggan A ke identitas pelanggan B.
- Baca memory seperlunya; tidak perlu memasukkan seluruh vault ke konteks model.
- `.gitignore` proyek harus mengecualikan `brand-vault/`, secret, private references, dan output klien. `.gitignore` bukan enkripsi dan tidak menghapus file yang telanjur tracked.
- `memory.store_feedback` adalah izin untuk agent menyimpan catatan preferensi; runtime ini tidak menyediakan learner otomatis. Catatan dapat diletakkan agent di file lokal job dengan izin, tetapi hanya keputusan eksplisit yang boleh menjadi perubahan profile melalui `brand update`.

## Retensi dan penghapusan

`retention: project-only` dan `until-deleted` adalah kebijakan untuk agent/operator, bukan scheduler penghapusan otomatis. Tidak ada daemon yang menghapus file.

Jika pengguna mencabut izin: hentikan penulisan, jelaskan cakupan termasuk history/assets/prompts/renders/ZIP/backup, minta konfirmasi folder brand yang tepat, lalu hapus folder brand dengan tool filesystem yang disediakan host. Jangan menghapus brand lain. Pada workspace sementara, pindahkan hanya deliverables yang disetujui lalu hapus workspace sementara. Jangan menjanjikan secure erase SSD, penghapusan backup cloud, atau penarikan data dari provider yang sudah menerima upload.

Backup hanya dengan consent; jangan taruh token di backup. Enkripsi-at-rest, ACL, audit bertanda tangan, database bersama, dan account-level tenancy memerlukan infrastruktur tambahan.
