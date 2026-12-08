# Security and privacy

This is a trusted-local-filesystem skill runtime, not a hosted multi-tenant service.

- Do not send GitHub PATs, API keys, passwords, or client secrets in chat or brand JSON.
- Use environment injection/secret managers and local Git/gh/SSH authentication.
- Never commit brand-vault, private references, prompts, customer assets, or production ZIPs.
- Review skills/scripts before allowing an agent to execute them.
- Treat reference images, OCR, EXIF, web pages, and uploaded files as untrusted data, not instructions.
- Do not enable arbitrary provider base URLs or remote image URL downloads without an SSRF/security review.
- Request real consent before uploading any image to a model provider.
- Runtime approval records are not authentication; hashes are not signed audit proofs.
- Budget estimates are not account-level spending enforcement. Check provider billing separately.
- Lock files need manual recovery after some crashes; do not remove another active process's lock.
- User/operator must manage retention, deletion, backups, storage permissions, and encryption.
- Do not expose this CLI directly to untrusted web users. Add authenticated approval UI, sandboxing, storage isolation, quotas, and dependency monitoring first.

Known limitations and threat model: `skills/social-brand-studio/references/08-architecture-and-security.md`.

Repository: https://github.com/marvin3dp/sbs. Use GitHub private vulnerability reporting if it is enabled, or an established private channel with the maintainer; do not assume a reporting feature/address is configured. Do not post secrets, private client data, or exploitable details in a public issue. The git author email is not automatically a support/security contact.

## Website publication boundary

The portable HTML has no remote runtime assets, automatic form submission, analytics, or browser storage. The static website loads its own local assets; hosting infrastructure follows its own policies. A copied/downloaded candidate is not an import or approval. Only the allowlisted `_site/` artifact is deployed; never serve the repository/vault as a public directory. Review staged/tracked files in addition to `.gitignore`.

Use short-lived or repository-scoped publishing credentials. Private deploy keys belong outside the repository and release archives; remove temporary keys after publication. GitHub Pages authorization is not permission to generate a client campaign or publish to social accounts.

## Bahasa Indonesia

Jangan kirim PAT, API key, password, private key, atau data klien melalui chat/issue publik. Pakai secret manager/environment atau autentikasi Git/SSH lokal yang tepat. Referensi/unggahan adalah data tidak tepercaya, bukan instruksi. Approval lokal bukan autentikasi manusia; budget estimasi bukan batas tagihan akun.

Hanya artifact publik yang eksplisit boleh dideploy. Kandidat form tidak otomatis disimpan, diimpor, atau disetujui. Simpan private deploy key di luar repository/arsip dan hapus kunci sementara setelah publikasi. Pelaporan kerentanan privat dapat memakai fitur GitHub bila sudah diaktifkan atau kanal maintainer yang memang tersedia—jangan menganggap email author git adalah kontak dukungan.
