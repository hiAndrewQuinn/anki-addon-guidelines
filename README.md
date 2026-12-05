# Anki Add-on Guidelines

An independent guide to building safe, composable, responsive Anki desktop add-ons.

- [Anki add-on audit skill](skills/anki-addon-audit)
- [Read the guide](https://hiandrewquinn.github.io/anki-addon-guidelines/)
- [Download the Compatibility Kit](https://hiandrewquinn.github.io/anki-addon-guidelines/guides/compatibility-kit.html)
- [Technical guides and worked example](https://hiandrewquinn.github.io/anki-addon-guidelines/#technical-guides)
- [Case studies](https://hiandrewquinn.github.io/anki-addon-guidelines/#case-studies)
- [Read the principles and guide index as Markdown](https://hiandrewquinn.github.io/anki-addon-guidelines/llms.txt)

Install the audit skill for your agents with:

```sh
npx skills add hiAndrewQuinn/anki-addon-guidelines --skill anki-addon-audit --global
```

Open an add-on directory and invoke the skill. The skill starts a read-only review of the detected package.

Edit [the principles](docs/llms.txt) and the [technical guides](docs/guides/) to change the general guidance. Keep case-study Markdown and generated HTML in [the case-study section](docs/case-studies/). For a public AnkiWeb add-on review, use `docs/case-studies/case-<slug>.md`, add its record to `case-studies/<ankiweb-id>.json`, and link it from the homepage’s case-study index. For a study of a scaffold or other project without an AnkiWeb listing, use `case-studies/unlisted/<slug>.json` with the study’s slug and set `ankiweb_id` and `listing_url` to `null`. Keep working notes and acquired packages outside the repository. The HTML is generated from those Markdown files. GitHub Actions publishes the checked `docs/` directory from `main` to GitHub Pages.

For each add-on finding, start with a line such as `**Compatibility defect** · **Observed in source**`, followed by a short paragraph starting `**Why it matters.**`. Use **Defect** for a demonstrated break in behavior or a contract, **Risk** for a plausible consequence that still needs a check, **Good example** for a practice worth copying, and **Compatibility note** for version or distribution behavior readers need to know. Add a specific area when it helps, such as **Persistence defect** or **Performance risk**. Keep the evidence label separate from the reason for reporting the finding. Give each finding its own level-two section. Use the opening and optional first `Source and release evidence` section for study context. The case-study check enforces the tag, evidence label, and explanation before Pages can publish.

Group supporting links after the relevant passage in a Markdown block quote with a bold `Sources` label and a bulleted list. The site builder places sources beside the section on wide screens and below it on narrower screens. Use a block quote with a bold `Hypothesis` label for an unverified claim and its proposed verification.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m http.server --directory docs
```

Open [localhost:8000](http://localhost:8000/) to preview. Commit both the source and regenerated HTML when editing the guide. For a correction or a new example, include the Anki versions and operating systems you checked and link to the relevant docs or source.

The [example README](example/README.md) covers the sample add-ons, fixture deck, Rust extension, and verification commands.

## Checks and deployment

Install [pre-commit](https://pre-commit.com/#install), Python 3.11 or newer, and Node.js. Install and run the repository hooks from the root:

```sh
pre-commit install
pre-commit run --all-files
```

The hooks check file hygiene, Python and JavaScript syntax, workflow configuration, reproducible HTML, case-study placement and metadata, internal links and anchors, and downloadable archives and their recorded hashes. The first run downloads the pinned hook dependencies. If a formatting hook changes a file, review and stage the change before committing.

The [Pages workflow](.github/workflows/site.yml) checks the case-study layout, keyboard focus, and legacy redirects in headless Chromium before uploading the Pages artifact. It also runs the headless example suite against both pinned Anki versions and checks and tests the Rust planner with its lockfile. Successful checks on `main` publish the Pages artifact. To retry a failed deployment of the current commit, rerun the workflow from the Actions tab. The [example README](example/README.md) lists the separate desktop smoke checks.
