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

No remote security reporting address is configured because no GitHub repository/maintainer identity has been published by this package. If you publish a repository, configure a private vulnerability reporting channel instead of requesting secrets in public issues.
