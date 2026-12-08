# Publishing SBS: repository + GitHub Pages

[English](PUBLISHING.en-US.md) · [Bahasa Indonesia](PUBLISHING.id-ID.md) · [Documentation](README.md)

## Publication targets

- Source: **https://github.com/marvin3dp/sbs**; branch `main`.
- English: **https://marvin3dp.github.io/sbs/**.
- Indonesian: **https://marvin3dp.github.io/sbs/id/**.
- Author identity: Marvin Edi Pratama. Git commit email is not a public website contact address.
- Runtime remains **2.0.0**; bilingual landing is **2.4.0**.

A build/commit is not evidence of deployment. Confirm the actual Actions run and live URLs before announcing that publication succeeded.

## Two outputs, one source

```bash
python tools/build_guide.py
python tools/build_site.py
python tools/preview_site.py --port 8000
# Open http://localhost:8000/sbs/
```

These compilers use only Python's standard library. Prepared public media must already match `assets/web/manifest.json`; generation dependencies are maintainer-only.

| Output | Role |
|---|---|
| `MULAI-DI-SINI.html` | One offline HTML file, Indonesian by default, with both embedded catalogs and all ten posters. Explicit `?lang=en-US` can start it in English. Noindex avoids treating this portable duplicate as a third localized landing. |
| `_site/index.html` | Fully rendered, indexable English HTML. |
| `_site/id/index.html` | Fully rendered, indexable Indonesian HTML. |
| `_site/assets/` | Allowlisted local responsive posters, three WOFF2 fonts plus licenses, original branding, and localized social cards. |
| `_site/sitemap.xml`, `robots.txt`, `404.html` | Two canonical locale URLs, discovery guidance, and a noindex bilingual error page. |
| `_site/build-manifest.json` | Hash inventory of generated public files. |

Only `_site/` is uploaded as the Pages artifact. No vault, uploads, tests, scripts, credentials, or whole source tree are copied to that artifact. `_site/` is gitignored; the self-contained HTML is committed.

The source repository itself is public distribution: inspect staged files as well as the website artifact. `.gitignore` does not protect secrets already tracked by git.

## First deployment

1. Authenticate securely on the machine doing the push, using GitHub CLI's browser flow or an appropriately scoped SSH/credential setup. Do **not** paste a PAT/password/private key into chat, commit it, or embed it in a remote URL.
2. Recheck the remote and staged file list. Use the supplied repository; do not create another repository or force-push over remote history.
3. Push reviewed `main` to `https://github.com/marvin3dp/sbs.git`.
4. In **Settings → Pages → Build and deployment**, select **GitHub Actions**. An authorized owner may instead create/update the Pages API configuration with `build_type: workflow`.
5. Run/watch **Publish GitHub Pages**. If Pages was enabled after the initial push, rerun the workflow or dispatch it manually.
6. Confirm both localized URLs, canonical/hreflang, social-card image responses, font/image loads, and the offline download after deployment.

An official GitHub CLI browser login may request repository/workflow scopes needed to push `.github/workflows/`; review the consent screen. For a repository-scoped credential, grant only the permissions actually needed. Pages activation may require owner/admin access beyond git push permission. Never weaken approval/protection rules merely to make a deployment green.

## Automated checks before deploy

`.github/workflows/pages.yml` installs test tools, recompiles the portable HTML, rejects generated drift, runs Python regressions and the fictional pilot demo, exercises all three browser suites, builds the public artifact, then uploads/deploys it through the official Pages actions. The deployment job has `pages:write` and `id-token:write`; ordinary test jobs are read-only. There is no client-brand approval or social publishing step.

`.github/workflows/test.yml` also covers Python 3.10/3.11/3.12 and browser regressions on pull requests/manual runs. An npm lockfile pins the optional Playwright wrapper.

## Localized SEO, without hidden behavior

Each locale has its own actual HTML, `<html lang>`, title, description, H1, navigation, FAQ, controls, question bank, and accessible artwork descriptions. Both pages declare reciprocal fully qualified `en-US` / `id-ID` / `x-default` alternates, with a self-canonical URL.

Open Graph/Twitter cards use localized text and real local **1200×630** JPEGs. JSON-LD identifies the actual author, website, source-code project, and localized page. It does not invent ratings, customers, prices, testimonials, or rich-result eligibility.

Language switches use normal localized links with progressive in-place enhancement. There is **no** browser-language/IP redirect, cookie, browser storage, external translation service, or automatic form transmission. A same-page switch preserves user values, the independently selected brand language, consents, candidate JSON bytes, active panel, agent/mode, and selected artwork. Back/Forward restores locale without reinitializing the form. The gallery and compact menu have their own switches inside native modality.

Brand names, CLI flags, HEX values, code tokens, and original poster text intentionally remain unchanged. Natural-language interface copy, descriptions, and alt text are localized.

Responsive 320/640/1080 image sources, WOFF2 fonts, selective font preload, a discoverable eager/high-priority lead poster, and deferred hidden full-image loading reduce the website payload. This is **not** a measured Core Web Vitals score or a ranking/indexing guarantee.

### Project-site robots limitation

The file is served at `/sbs/robots.txt`, but crawler robots rules are controlled at the origin root `/robots.txt`, not inside a project subpath. The project copy is informational; it does not override `marvin3dp.github.io`'s root policy. The sitemap is independently available at `/sbs/sitemap.xml`. Search Console verification/submission, a custom domain, and origin-root configuration require separate authorized access and are not implied by this build.

## Changing the deployment URL

Edit `site/publication.json`, rebuild both outputs, and update README/docs/workflow assumptions consistently. Check absolute canonical/alternates/social URLs, asset base paths, static language links, sitemap, and the protected preview mount. Do not blindly replace URLs in the compiled HTML.

The local preview server intentionally exposes only generated, allowlisted public paths. It is a development preview—not a production authentication service.
