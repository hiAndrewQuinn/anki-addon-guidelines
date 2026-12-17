# Performance and the Rust boundary

> Keep reviews responsive and move CPU-heavy work into Rust behind a thin Python interface.

Make the fast path predictable. Keep imports, hook callbacks, and card flips cheap, and benchmark a separate bulk path for expensive work. Anki's Python collection APIs already call a Rust backend. Batch through those APIs before writing another native layer.

## Measure the feature the user feels

Measure startup with and without the add-on, the time from an action to visible feedback, and review latency while the add-on has work pending. For bulk jobs, record the collection read, computation, collection write, and UI update separately. Use the same synthetic collection, Anki version, platform, and workload for both runs. Report a median and a tail measurement or range, and say whether startup and first-use costs are included.

For custom table columns, check whether any active column needs your data before fetching it. Share common inputs among the columns of one row. Benchmark with only built-in columns visible, then with custom columns enabled. Record lookups per row, first fetch latency, and warm scrolling separately. [Advanced Browser case study](../case-studies/case-advanced-browser.md#keep-the-built-in-row-path-cheap)

| Symptom | First measurement |
| --- | --- |
| Reviewer pauses during a job | Event-loop delay or card-flip latency while the job runs. |
| Bulk preview is slow | Snapshot read time and the time to produce the plan. |
| Rust version feels the same | Time spent converting values, waiting for the collection queue, and writing changes. |
| Anki starts slowly | Import and native module load time before the reviewer is usable. |

[Anki Python layer and Rust backend](https://github.com/ankitects/anki/blob/main/pylib/README.md) · [Anki background operations](https://docs.ankiweb.net/addons/background-ops)

## Cache collection-derived views

Tie the cache and any objects that read from the collection to the current open collection. Discard them when that collection closes or reopens. A modification timestamp tells you about freshness within one collection. Include a separate collection identity or generation and any inputs that can change without a collection write, such as the scheduler day for a forecast. Test a warm cache across a profile switch and across a day rollover with unchanged data. [Review Heatmap case study](../case-studies/case-review-heatmap.md#bind-the-report-to-the-open-collection)

## Keep Python thin

Keep hooks, Qt, and collection operations in Python. Move an entire batch of CPU-heavy transformations into Rust, pass plain values once, and return a plan. Reuse the same fixtures for the Python and Rust implementations and compare their outputs. Reserve collection serialization for work that needs the collection. A pure planning phase can run outside that queue after the snapshot is captured.

When a job prepares data independently and later writes to a collection, capture the collection generation before preparation. Recheck it when handing the result to the collection queue and again when the queued write begins. Test a profile switch while preparation is pending. [AnkiConnect case study](../case-studies/case-anki-connect.md#check-the-collection-again-before-storing-prepared-media)

When draining a queue on Anki's main thread, account for host APIs that flush already queued callbacks before returning. Guard against nested drains, let the outer loop pick up the remaining work, and make late callbacks harmless after stop. Test nested dispatch and shutdown with a fake scheduler. [Anki MCP Server case study](../case-studies/case-anki-mcp-server.md#keep-the-request-drain-from-running-inside-itself)

With PyO3, copy or extract Python-owned inputs before detaching from the Python interpreter, compute over owned Rust values, then convert the result back. Detaching can let other Python threads run. The caller still needs to run expensive work off the UI thread, and the job needs bounded inputs and concurrency. Keep cancellation cooperative where the work supports it. Otherwise distinguish discarding the result from interrupting the work. The demo limits notes and total tag text per preview. For larger tasks that can survive a view closing, consider a per-profile job budget so repeatedly reopening the view cannot fill the queue. [PyO3 parallelism](https://pyo3.rs/main/parallelism)

## Measure the boundary before shipping it

Include marshalling and result conversion in the Python-versus-Rust benchmark. Also run a collection-backed comparison with real reads and writes. A native planner can be faster while the overall operation stays dominated by collection calls. Keep the two numbers separate.

For an in-process extension, target the Anki runtime's Python ABI, OS, and architecture. An `abi3` build can reduce the Python-version matrix when your binding supports it. Platform artifacts still need testing against actual Anki builds. Load the extension on demand and give unsupported users a clear fallback or a clear installation error. A native extension shares Anki's process and can crash it.

The worked add-on ships a portable Python implementation and provides a buildable native alternative. Its benchmark exists to show where the boundary pays off, including cases where Anki's collection operations dominate.

[Maturin distribution](https://www.maturin.rs/distribution.html) · [Worked example](worked-example.md)
