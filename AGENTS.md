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
