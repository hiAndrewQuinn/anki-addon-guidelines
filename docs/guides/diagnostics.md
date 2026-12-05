# Logging and diagnostics

> Record enough to replay a failure and keep study data out of routine logs.

## Log events at workflow boundaries

Use a logger owned by the add-on and avoid configuring Anki's root logger. Record start, completion, cancellation, stale results, and errors at meaningful state transitions. Include an operation ID local to the session, a stable event name, elapsed time, and counts where useful. A debug line such as `request=18 event=discarded reason=stale_render` makes an ordering bug replayable without capturing a note.

Omit note bodies, profile paths, media filenames, deck names, credentials, and raw service replies. Generic exception messages and tracebacks can contain a path or remote content. Use an allowlist of event fields and sanitized error categories for a report that might leave the machine.

At shutdown, detach, flush, and close the handlers your add-on owns while their Qt objects are still alive. Leave the process-wide shutdown callback registered. Test normal Anki exit with an independent logger and check that its handler stays open until its usual shutdown point. [Anki Add-on Template case study](../case-studies/case-abdnh-anki-addon-template.md#close-only-the-log-handlers-you-own)

## Bound the cost

Prefer a bounded in-memory history for short diagnostics. For a file log, make persistence an explicit choice, rotate by size, bound retention, and avoid doing file I/O in a hot hook. Expose a reviewable report and keep sharing user-triggered. A report should say what it includes and whether it covers just this session.

If there is a legitimate need to capture a verbose trace temporarily, make the scope and expiry visible. Test that enabling diagnostics leaves review responsive, and that your own logger does not duplicate records from Anki or other add-ons.

[Python logging handlers](https://docs.python.org/3/library/logging.handlers.html) · [Troubleshooting](troubleshooting.md) · [Reviewer worked example](pronunciation-example.md)
