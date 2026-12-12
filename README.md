<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/sbs-lockup-dark.svg">
  <img alt="SBS — Social Brand Studio" src="assets/brand/sbs-lockup-light.svg" width="360">
</picture>

# Brand first. Always.

**A portable Agent Skill for social content with a point of view.**

SBS gives your agent a complete creative workflow: understand the references, ask the right questions, remember an approved brand, develop the direction, compose the work, and review it before export. Not one template for every brand. Not an automatic posting bot.

**English** · [Bahasa Indonesia](README.id-ID.md)

[Explore the studio](https://marvin3dp.github.io/sbs/) · [Open the offline guide](MULAI-DI-SINI.html) · [Installation](INSTALL.md) · [Workflow](docs/WORKFLOW.en-US.md) · [Documentation](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/cover-en-US-dark.jpg">
  <img alt="Brand first, always: an SBS editorial cover with three original fictional REKA concept posters in distinct neon and warm editorial families." src="assets/readme/cover-en-US-light.jpg" width="1600">
</picture>

## Start with your agent

Requires Node.js **22.20+** for the Vercel Skills installer. Review the skill and confirm the installation target when prompted.

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio
```

Or explicitly address Claude Code, Codex, and Cursor:

```bash
npx skills add marvin3dp/sbs --skill social-brand-studio \
  -a claude-code -a codex -a cursor --copy
```

Then start the conversation:

```text
Use social-brand-studio. First ask whether this is a new or saved brand.
Ask for my primary HEX, audience, goal, cleared assets, and memory consent.
Read references as a system: type, crop, density, palette, and gesture.
Keep distinct visual directions in separate profiles. Show me one actual
pilot per profile; do not start a batch until I approve the image.
```

Installation adds instructions and bundled resources—not vision, image generation, filesystem access, API credit, or permission to publish. Claude Code is not the same as the Claude web/chat app. For a host without Agent Skills support, use [MASTER-PROMPT.md](MASTER-PROMPT.md) and state which tools are actually available. [Full installation guide →](INSTALL.md)

## One workflow. Distinct brands.

| Stage | What SBS does |
|---|---|
| **Ask** | Adaptive discovery from a 26-question bank, normally 3–4 questions per turn. Primary color and relevant brand details come before production. |
| **Remember** | Separate profiles, assets, history, revisions, and job snapshots. Only appropriately approved answers become brand memory. Campaign exceptions stay in the campaign. |
| **Direct** | Analyze references as visual principles; develop the brief, art direction, copy, crop, type, and composition—not just an image prompt. |
| **Make** | Compose real pilot artwork with cleared assets or an available image tool; prepare plans, captions, alt text, and previews. |
| **Review** | Gate brand → brief → direction → copy → **actual style pilot** → batch → QA → final. Changed inputs invalidate affected approvals. |
| **Export** | PNG/JPEG, editable-text SVG, layout JSON, preview, caption/alt, and a final-gated ZIP. No automatic social publishing. |

Built-in layout grammars span **twelve editorial visual families** (`3:4 / 4:5` portrait) plus four basic layouts that also support square/story formats. Complex custom compositions need suitable tools or an extension.

[Read the complete workflow →](docs/WORKFLOW.en-US.md) · [Runtime CLI →](skills/social-brand-studio/references/06-runtime-cli.md)

## Twelve visual families. Sixty concept studies.

Twelve separate visual families—not a blended default palette: **Bold / Neon**, **Warm / Editorial**, **Urban / Emerald**, **Kinetic / Run**, **Studio / Ad**, **Swiss / System**, **Atelier / Plum**, **Riso / Lilac**, **Quiet / Luxe**, **Organic / Form**, **Y2K / Digital Pop**, and **Bauhaus / Mod**.

<img src="assets/readme/study-index.jpg" alt="All sixty fictional REKA studies across twelve visual families: Bold–Neon, Warm–Editorial, Urban–Emerald, Kinetic–Run, Studio–Ad, Swiss–System, Atelier–Plum, Riso–Lilac, Quiet–Luxe, Organic–Form, Y2K–Digital Pop, and Bauhaus–Mod, five distinct works each." width="1600">

These are **two preserved runtime pilots plus fifty-eight landing studies**. REKA and the photographed adults are fictional; the photographs are AI-generated. They are not commissioned client work, an approved campaign, or evidence of aesthetic approval. The poster text remains in its original language; the website translates the surrounding descriptions and alt text. Uploaded mood references are not distributed.

[Study files and provenance →](examples/landing-studies/README.md) · [Rights and limits →](NOTICE.md)

## Your brand, before production

The landing is also a useful local briefing desk:

- **Brand File:** three input panels, live identity proof, five explicit HEX colors, contrast checks, font-license confirmation, and separate memory consent.
- **Studio Dispatch:** four agent targets and three instruction modes; commands are previewed, never executed by the page.
- **Two languages:** English at [`/sbs/`](https://marvin3dp.github.io/sbs/), Indonesian at [`/sbs/id/`](https://marvin3dp.github.io/sbs/id/). Switch explicitly without losing inputs, consents, the candidate JSON, selected agent, or artwork.
- **Portable by design:** [MULAI-DI-SINI.html](MULAI-DI-SINI.html) works as one self-contained offline file. No analytics, cookies, browser storage, automatic form submission, or remote runtime assets in that file.

A downloaded/copied JSON file is an **unapproved candidate**. Opening a gallery, choosing a visual route, switching language, or selecting an agent does not approve a palette, save memory, import a brand, authorize a provider, or start production.

## Run the local toolkit

Python **3.10+** is required for the optional bundled renderer/validator. From a source checkout:

```bash
python -m venv .venv
# Windows: use .venv\Scripts\python.exe instead of .venv/bin/python
.venv/bin/python -m pip install -r skills/social-brand-studio/requirements.txt
.venv/bin/python skills/social-brand-studio/scripts/studio.py \
  --vault ./brand-vault doctor
.venv/bin/python examples/demo_run.py --vault ./demo-vault
```

The demo uses fictional approval fixtures for setup and stops at `STYLE_PROBE_READY`. It does not invent human style/final approval, run a paid generation request, or produce an approved batch. Keep actual brand vaults outside this repository.

## Work on SBS

The skill is portable on its own; the landing has no frontend framework or Node runtime dependency.

```bash
# Compile the self-contained HTML and static English/Indonesian Pages site
python tools/build_guide.py
python tools/build_site.py
python tools/preview_site.py --port 8000
# Open http://localhost:8000/sbs/
```

For tests, media generation, source layout, and contribution rules, see [CONTRIBUTING.md](CONTRIBUTING.md). For Pages settings, localized SEO, and safe publishing, see [Publishing](docs/PUBLISHING.en-US.md). The Pages artifact contains only an explicit public-file set—not a vault or the whole repository.

## Clear boundaries

- Passing tests is **not aesthetic approval**. Show the real pilot and request human review.
- Local approval records are a workflow audit, not human authentication or a sandbox around every host tool.
- Image-generation access, model choice, upload permission, and billing must be checked for the actual host. The optional API adapter is mock-tested, not certified against a paid account; an estimate ledger is not an account-level spending cap.
- No built-in raster OCR, automatic segmentation, native Figma/PSD/video delivery, cloud tenancy, automatic retention, scheduler, analytics, or social posting.
- Check licenses, generated-image terms, likeness, and trademark risks before commercial reuse.

---

Created by **[Marvin Edi Pratama](https://github.com/marvin3dp)**. Runtime **2.0.0** · bilingual landing **2.4.0**.

Code and instructions: [MIT](LICENSE). Bundled fonts: their respective SIL OFL licenses. See [NOTICE.md](NOTICE.md) for media provenance and limitations. Independent project; no provider endorsement implied.
