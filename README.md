# Anki Add-on Guidelines

An independent guide to building safe, composable, responsive Anki desktop add-ons.

- [Anki add-on audit skill](skills/anki-addon-audit)
- [Read the guide](https://hiandrewquinn.github.io/anki-addon-guidelines/)
- [Download the Compatibility Kit](https://hiandrewquinn.github.io/anki-addon-guidelines/guides/compatibility-kit.html)
- [Technical guides and worked example](https://hiandrewquinn.github.io/anki-addon-guidelines/#technical-guides)
- [Read the principles and guide index as Markdown](https://hiandrewquinn.github.io/anki-addon-guidelines/llms.txt)

Install the audit skill for your agents with:

```sh
npx skills add hiAndrewQuinn/anki-addon-guidelines --skill anki-addon-audit --global
```

Open an add-on directory and invoke the skill. It checks the package root and asks for confirmation before starting the review.

Edit [the principles](docs/llms.txt) and the [technical guide sources](docs/guides/) to change the site. The HTML is generated from those Markdown files. GitHub Pages serves the `docs/` directory on `main`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m http.server --directory docs
```

Open [localhost:8000](http://localhost:8000/) to preview. Commit both the source and regenerated HTML when editing the guide. For a correction or a new example, include the Anki versions and operating systems you checked and link to the relevant docs or source.

The [example README](example/README.md) covers the sample add-ons, fixture deck, Rust extension, and verification commands.
