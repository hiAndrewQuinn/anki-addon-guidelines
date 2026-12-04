# Refactor a legacy add-on in four commits

> Keep one observable behavior stable while replacing a wrapper, blocking callbacks, and shared mutable state.

The teaching add-on adds **Legacy Tag Audit: Inspect selection** to the Browser's Edit menu. Selecting all five notes from the [Tag Normalizer fixture](../downloads/guidelines_demo.apkg) should report three notes with the legacy tag. It should leave the notes untouched. Every checkpoint runs that regression through the real Browser entry point.

The initial add-on works and includes deliberate design flaws. Build or test it only in a disposable profile. Use the finished archive for the complete exercise.

[Download the finished audit add-on](../downloads/legacy-tag-audit.ankiaddon) · [Finished audit test report](../downloads/legacy-audit-report.json) · [Browse its source](https://github.com/hiAndrewQuinn/anki-addon-guidelines/tree/main/example/refactoring_lab)

## Start with a characterization test

The [baseline commit](https://github.com/hiAndrewQuinn/anki-addon-guidelines/commit/9a9c80c) wraps `Browser.setupMenus`, reads rules from disk inside the action callback, and writes the result to a module global. The test opens the Browser, triggers the command, and checks its count and the unchanged collection. Establish this baseline before editing the design.

## Replace the private wrapper

The [hook commit](https://github.com/hiAndrewQuinn/anki-addon-guidelines/commit/57b2b99) registers the action through `browser_menus_did_init` and gives it a namespaced object name. Repeating registration leaves exactly one command. This is a safe small step with a new assertion and the original audit still working.

## Move slow work off the UI thread

The [worker commit](https://github.com/hiAndrewQuinn/anki-addon-guidelines/commit/3f380ed) captures the Browser selection on the main thread. A collection-bound query reads the tags, then a separate worker reads the local rule and calls a pure counting function. The test holds the rule read open and verifies that the action has returned and the result waits for the worker. A direct test checks that case differences and repeat tags still count a note once.

## Give the workflow one owner

The [request ownership commit](https://github.com/hiAndrewQuinn/anki-addon-guidelines/commit/674fff9) gives each Browser a controller. It owns a request counter and explicit idle, pending, and closed states. The reducer accepts the current request once. The effect layer checks the collection and current selection before showing the count. The regression starts a second audit and delivers its result before the first. Only the result for the newer selection is presented. A superseded worker can still finish. For expensive work, limit or coalesce requests as well as guarding which result you show.

## Reproduce a checkpoint

Clone the [repository](https://github.com/hiAndrewQuinn/anki-addon-guidelines), then run from the checkout. Use the same commit for the archive and probe. This keeps the test at each step honest about what the code then supported.

```sh
checkpoint=674fff9
python3 example/refactoring_lab/build.py audit.ankiaddon --ref "$checkpoint"
git show "$checkpoint:example/refactoring_lab/probe.py" > audit-probe.py
python3 example/compatibility_kit/run.py \
  --anki 24.06.3=anki --artifact audit.ankiaddon \
  --fixture docs/downloads/guidelines_demo.apkg --check audit-probe.py
```

Use a new kit run for each checkpoint. The archive identity is kept stable so manual installation replaces the earlier sample. Changing a real add-on's extension point or worker model can have different costs. Preserve the user-visible contract first, and add an assertion for the failure the next step is meant to prevent.

[Compatibility Kit](compatibility-kit.md) · [When to propose a hook upstream](upstream-hooks.md)
