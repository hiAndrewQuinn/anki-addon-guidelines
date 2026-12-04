# Failure-injection lab

> Force failures at known points and check what the user can still trust afterward.

Use the [Compatibility Kit](../downloads/anki-compatibility-kit.zip) on a disposable Linux desktop profile. The kit ships test-only probes beside the release archives. The production add-ons do not have debug switches, injected delays, or intentional errors.

## Run named scenarios

From the extracted kit directory:

```sh
python3 run.py \
  --anki 24.06.3=anki \
  --artifact fixtures/tag_normalizer_v2.ankiaddon \
  --fixture fixtures/guidelines_demo.apkg \
  --check failure_probe.py > failure-report.json
```

Omit `--case` to run all four Tag Normalizer cases. Repeat `--case NAME` to select a subset, for example `--case failed-write --case closed-profile`. Each scenario waits for a specific event or operation state before advancing. There is no guess about whether the worker finished before the test reached the interesting part.

| Case | What the probe controls | What the report verifies |
| --- | --- | --- |
| `late-preview` | Pause a planner, close its dialog, open a replacement, then release the original result. | The original result is delivered, the retired dialog stays closed, and the replacement remains idle. |
| `failed-write` | Raise at the call to save the batch, after the add-on validates the approved edits. | One save attempt fails, the controller returns to a retryable state, and all fixture tags remain the same. |
| `closed-browser` | Dispose of the Browser that owns a preview while its planner is pending. | The result arrives after the Qt widgets are gone, and the completion retires the workflow without touching them. |
| `closed-profile` | Unload the actual profile with a planner still pending, then release the result. | The collection is closed when the original result arrives, its scope is invalid, and reopening preserves all fixture tags. |

The save fault happens before Anki's backend writes anything. Testing how Anki handles an interruption inside a real transaction would require a different injection point. A file write or remote request also needs its own recovery checks.

[Tag Normalizer test report](../downloads/failure-lab-report.json)

## Advance a card with audio pending

Use the separate audio probe with the pronunciation release and deck:

```sh
python3 run.py \
  --anki 24.06.3=anki \
  --artifact fixtures/guidelines_pronunciation.ankiaddon \
  --fixture fixtures/guidelines_pronunciation.apkg \
  --check audio_failure_probe.py --case late-audio > audio-report.json
```

The test holds a valid answer's audio lookup, rates the disposable card through the reviewer, and waits for a different card. It then completes the original lookup and checks that no audio is queued. A test observer stands in for physical playback. The rating deliberately changes the disposable card's scheduling. The audio command itself does not rate cards.

[Audio test report](../downloads/failure-audio-report.json)

## Keep the failure that found a bug

The Browser-destruction case initially failed. Closing a parent Browser can destroy a child dialog without the explicit dialog-finish path that normally retires its state. The Python completion still held a reference to the wrapper, and the next render tried to touch a deleted Qt control. The fix checks the wrapper at dispatch and retires the workflow before rendering. Keep the case even when a test for clicking Close already passes.

For your own add-on, pick a boundary you own, block it with a controllable gate, then assert something a user can observe after the failure. Run the normal install and feature tests alongside fault cases. It is possible to handle every failure gracefully and still ship a feature that never succeeds.

[Compatibility Kit](compatibility-kit.md) · [Failure case studies](../case-studies/failure-cases.md) · [Functional design](functional-design.md)
