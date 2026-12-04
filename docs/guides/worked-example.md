# Tag Normalizer worked example

> Preview a tag migration, catch a conflict with another add-on, and compare Python and Rust on the same work.

The Browser add-on renames `guidelines_demo::legacy` to `guidelines_demo::current` on selected notes. It preserves unrelated tags and keeps an existing destination tag. The example uses a fixed demonstration rule, performs no network requests, and creates no private collection data. The optional conflict fixture makes a competing edit through Anki's own operation queue.

## Install on a disposable profile

- [Tag Normalizer add-on](../downloads/guidelines_tag_normalizer.ankiaddon)
- [Conflict Fixture add-on](../downloads/guidelines_conflict_fixture.ankiaddon)
- [Synthetic five-note deck](../downloads/guidelines_demo.apkg)
- [Browse the source and build instructions](https://github.com/hiAndrewQuinn/anki-addon-guidelines/tree/main/example)

Create a spare desktop profile. Install both add-ons from **Tools → Add-ons → Install from file**, restart Anki, then import the deck. The desktop example was verified in Anki **24.06.3 on Linux x86-64**. Its collection and loopback sync tests also passed with Anki **26.09.5**. The ready-to-install archives use Python and require no extra dependencies. The optional native build is described below.

## Preview, apply, undo

1. Open the Browser and search for `tag:guidelines_demo::fixture`. Select all five notes.
2. Choose **Edit → Tag Normalizer: Preview selection…**. In the dialog, choose **Preview Browser selection**. The preview lists three notes, their IDs, and the before-and-after tags for each.
3. Choose **Apply preview**. Search for `tag:guidelines_demo::current` and expect four notes. Preview the same five notes again and expect no changes.
4. Use **Edit → Undo** in Anki. Search for `tag:guidelines_demo::legacy` and expect the original three notes.

The selected IDs are checked when the user confirms. After confirmation, the operation uses the approved IDs even if the user later changes the Browser selection.

## Reproduce a conflict and a late result

1. Preview the five notes again. Leave the dialog open, switch back to the Browser, and choose **Edit → Conflict Fixture: Change one selected tag**. The fixture adds `guidelines_demo::conflict` to one selected synthetic note that has the legacy tag and appears in the plan.
2. Return to the preview and choose **Apply preview**. The add-on refuses the old plan and writes none of the proposed changes. Preview again and check that the new plan preserves the conflict tag.
3. Study a card from the synthetic deck. The answer contains both small add-on badges. Both filters extend the incoming HTML, and the synthetic template marker limits the badges to this exercise.
4. Start a preview and close the dialog while it is preparing, then reopen it. The new dialog starts idle. The deck is small, so the preview may finish before you can close it. The [desktop smoke test](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/tests/desktop_smoke.py) closes the dialog before the event loop delivers the result and checks that the replacement stays idle. The [pure workflow tests](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/tests/test_workflow.py) deterministically deliver two results in reverse order.

## Follow one edit through the code

| Step | What owns the decision or effect |
| --- | --- |
| Read selection and tags | The Browser dialog captures selected IDs on the UI thread. A collection-bound query snapshots their tags. |
| Produce a preview | A pure planner receives only IDs and tags. It returns immutable edits with before-and-after values. The controller runs it outside the collection queue. |
| Accept a result or confirmation | The pure transition checks the current state and request ID and returns the next state and, when needed, a command. |
| Apply a confirmed plan | One `CollectionOp` confirms collection identity, fetches fresh notes, checks the tag preconditions, then saves one batch. Unrelated field edits survive. |
| Handle closure and recovery | The dialog retires its UI state. A profile close or temporary collection close also invalidates the collection scope. A write already in progress can finish under the old scope and stays undoable. |

The dialog allows one preview at a time and bounds both the number of selected notes and the total size of their tags. Closing the dialog drops its result. A new dialog can start while the earlier bounded job finishes. The reducer still rejects obsolete and duplicate messages, which lets the test exercise ordering without adding a delay or a debug button to the released add-on. An unrelated change to a note field can survive because the writer modifies tags on the freshly read note. Changed tags on a note in the plan abort the whole operation before the first write. A previously untouched note that became eligible remains untouched until the next preview. This relies on other writers participating in Anki's collection operation queue.

[Functional design](functional-design.md) · [Composability](composability.md) · [Security](security.md)

## Compare Python and Rust

Both planners receive the same input and produce the same plan. The PyO3 wrapper converts inputs to owned Rust data, detaches from Python for the pure computation, then returns the result for conversion to the same Python edit records. The universal archive uses Python. To try the optional ABI3 extension, follow the [native build instructions](https://github.com/hiAndrewQuinn/anki-addon-guidelines/tree/main/example#build-the-optional-rust-planner).

One Linux x86-64 run on an Intel i7-1165G7 used Anki 24.06.3's collection library and CPython 3.12. The Rust extension was built in release mode with PyO3 0.29.3. Eleven samples per row are shown as median and range, in milliseconds.

| Workload | Python | Rust |
| --- | ---: | ---: |
| 20,000 snapshots, planner only including conversions | 17.56 [16.75–34.05] | 14.52 [12.76–30.63] |
| 1,000 notes, collection-backed planning stage | 0.93 [0.72–1.56] | 0.60 [0.54–1.01] |
| 1,000 notes, collection read + plan + write | 22.79 [20.92–33.82] | 22.41 [20.55–26.79] |

Rust reduced the median planning time in this run. The total ranges overlap, and reads and writes dominate this workload. The benchmark excludes startup, Qt rendering, time waiting for the operation queue, and Undo. Keep the portable Python path for a transformation this small, and measure heavier transformations before taking on native release work.

[Performance guide](performance.md) · [Benchmark source](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/benchmark.py)

## Rehearse recovery

Export the synthetic deck before editing. After apply, verify Undo. To practice recovery independently, import the pre-edit export into a second empty profile and check that it has five notes, including three legacy notes. Import into the second profile so later edits in the first profile do not obscure the check. For collections with media, choose an export that includes it.

To practice a retry, create the conflict above, refresh the preview, and reapply. Running the same normalization again gives an empty plan. The archive writes one batch and has no separate progress record to repair. If you expand it into multiple independently committed batches, track completed work and describe what remains after a failure.

The [loopback sync test](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/tests/sync_smoke.py) starts a temporary local sync server, transfers the original collection to a second client, and verifies that the tag changes arrive through incremental sync. If you disable the add-on after applying, the new tags remain usable in Anki.

[Sync, migrations, and recovery](recovery.md) · [Troubleshooting](troubleshooting.md)
