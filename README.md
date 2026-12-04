# Anki Add-on Guidelines

An independent guide to building safe, composable, responsive Anki desktop add-ons.

- [Read the guide](https://hiandrewquinn.github.io/anki-addon-guidelines/)
- [Read the full guide as Markdown](https://hiandrewquinn.github.io/anki-addon-guidelines/llms.txt)

Edit [the Markdown source](docs/llms.txt) to change the guide. The HTML is generated from that file. GitHub Pages serves the `docs/` directory on `main`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m http.server --directory docs
```

Open [localhost:8000](http://localhost:8000/) to preview. Commit both the source and regenerated HTML when editing the guide. For a correction or a new example, include the Anki versions and operating systems you checked and link to the relevant docs or source.
