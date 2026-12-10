# Repository contributor instructions

This repository packages one portable Agent Skill and its optional local Python runtime.

- Keep every runtime dependency/resource inside `skills/social-brand-studio/`; Vercel Skills copies that directory, not the whole repo.
- Keep SKILL.md concise with standard frontmatter and progressive disclosure.
- Run `python -m unittest discover -s tests -v` after changing schemas/state/rendering.
- Demo/test approvals are fictional fixtures. Do not auto-approve any real user's brand, copy, style probe, or final render.
- Never store user/client data, screenshots from the original request, or secrets in this repo. Use a separate vault.
- Never call live paid APIs or publish content from tests/CI without explicit user authorization.
- Document implemented vs mocked vs host-required features accurately.
- Installing instructions does not grant image/vision/OCR/publishing tools.
- Do not add a dependency on LangGraph or a provider SDK unless a concrete orchestration need justifies it.
- Maintain font licenses and demo provenance notices.
- Do not merge the two reference profiles or equate unit-test success with design acceptance.
- Render one real style probe per profile before batch work; preserve actual user approval gates.
- Rebuild the offline landing with `python tools/build_guide.py` after editing `site/`; visually inspect desktop/mobile screenshots as well as running browser tests.
- The HTML guide must be self-contained: no CDN, analytics, external scripts, external fonts, or remote images.

## Bilingual publication layer

- Keep `en-US` and `id-ID` copy catalogs/key parity and all 26 real question IDs. Update both locales when changing interface text.
- Web: English root + Indonesian `/id/`, static translated content and explicit language links. Never add browser-language redirects, analytics, storage, or automatic form submission.
- Language is presentation only: preserve form values, brand language, consents, candidate bytes, panel, agent/mode, and artwork state. Preserve native modality, focus, swipe intent, reduced motion and particle behavior.
- Rebuild `MULAI-DI-SINI.html` and `_site/` after site changes; run Python and all three browser suites. Do not commit `_site/`, browser artifacts, credentials, or private assets.
- Pages uses only an allowlisted public artifact with local assets, not the whole source tree. Publishing the website never grants client-brand/style/final approval or social-account publishing permission.
- Preserve the bundled runtime resources (`skills/social-brand-studio/`) and the forty study artworks across eight visual families during landing-only changes; renderer/provider/schema changes need their own review.
- See `CONTRIBUTING.md` and `docs/README.md` for source/build/language rules.
