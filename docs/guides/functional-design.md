# Functional design and explicit state

> Put decisions in pure functions, give state an owner, and make workflows replayable.

Treat domain logic as a function of its inputs. Pass the current data and rules as values. Return a result, a proposed change, or a request for an effect. Keep clocks, random identifiers, widgets, the collection, files, and network calls at the boundary. An add-on author or coding agent can inspect the input and result of a pure function without reproducing the current Qt session.

The worked example's planner takes a snapshot of note IDs and tags and returns edits with before-and-after values. It cannot change a note. The collection layer interprets the returned edits after the user confirms and the preconditions still hold.

[Functional Core, Imperative Shell](https://www.destroyallsoftware.com/screencasts/catalog/functional-core-imperative-shell) · [Elm commands and subscriptions](https://guide.elm-lang.org/effects/)

## Find the state machines hiding in callbacks

Inventory every workflow that spans more than one event. Look for an enabled button used as a permission check, a future stored on a global, and flags whose combinations encode phases. Write down who owns each state, which events can reach it, what it may request, and what clears it. Model independent workflows independently, and model a window's lifetime separately when it can end during any phase.

| State | Accepted event | Result |
| --- | --- | --- |
| Idle or ready | Preview requested | Enter preparing with a fresh request ID. |
| Preparing | Matching preview result | Enter ready with a plan, or report failure. |
| Preparing | New preview requested | Begin a new request and discard completions from the earlier request. |
| Ready | User confirms | Enter applying and request one collection operation. |
| Applying | Write completes or fails | Report the committed count or the reason to preview again. |
| Any open state | Dialog closes or collection becomes unavailable | Invalidate UI work and discard late messages. |

Use Rust enum variants with their own payloads, and keep matches exhaustive. In Python, use frozen dataclasses with immutable fields or a typed union. A frozen dataclass can still contain a mutable list, so make nesting explicit. A data type should make impossible combinations hard to represent. Combine states that accept the same events and differ only in feedback. The demo returns to idle with an error message after a failed operation, since the next action is another preview in either case.

Here is the acceptance rule as a pure Rust transition. This example uses a generic plan so the state machine can be tested independently of Anki note data.

```rust
enum Preview<Plan> {
    Idle,
    Preparing { request: u64 },
    Ready(Plan),
    Closed,
}

fn receive<Plan>(state: Preview<Plan>, request: u64, plan: Plan) -> Preview<Plan> {
    match state {
        Preview::Preparing { request: active } if request == active => Preview::Ready(plan),
        unchanged @ (Preview::Idle | Preview::Preparing { .. }
                     | Preview::Ready(_) | Preview::Closed) => unchanged,
    }
}
```

[Harel's statecharts paper](https://weizmann.esploro.exlibrisgroup.com/esploro/outputs/journalArticle/STATECHARTS---A-VISUAL-FORMALISM-FOR/993262112803596) · [Rust enums](https://doc.rust-lang.org/book/ch06-00-enums.html) · [Python exhaustiveness checking](https://typing.python.org/en/latest/guides/unreachable.html)

## Process messages under one owner

An actor-style controller owns its workflow state and processes messages serially. A hook, button, or worker completion sends a message. The controller runs a pure transition, commits the next state, then executes any returned command. Results come back as messages with their request ID. For dialog state, Anki's UI event loop can provide that serialization. An add-on needs no separate runtime just to own a queue.

Keep the collection lifetime in the scope of the operation. Closing a dialog can retire its UI state while an explicitly approved write is already running. A transition to closed is never evidence that the write was rolled back. Check collection identity at execution, and report committed work through the normal Anki update and undo path.

[Erlang processes and messages](https://www.erlang.org/doc/system/ref_man_processes.html) · [Qt thread affinity](https://doc.qt.io/qt-6/threads-qobject.html)

## Replay difficult sequences

Write a test that starts preview A, starts B, receives B, then receives A. Confirm that only B's plan can be applied. Add duplicate confirmation, failed preview, and closure during a pending job. Exercise the reducer without Qt and verify the effect layer separately with real collection operations. If the event space grows, generate sequences and check invariants such as at most one apply per approval.

[Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) · [Worked example](worked-example.md)
