import unittest

from guidelines_tag_normalizer.planner import SOURCE_TAG, TARGET_TAG, Snapshot, TagEdit, plan_tags
from guidelines_tag_normalizer.workflow import (
    Applying, ApplyRequested, Closed, CloseRequested, Failed, Idle, PlanPrepared,
    Planning, PreparePlan, PreviewRequested, ReadNotes, Ready, SnapshotRead,
    WriteEdits, WriteFinished, transition,
)


def advance(state, *messages):
    commands = []
    for message in messages:
        state, command = transition(state, message)
        if command is not None:
            commands.append(command)
    return state, commands


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.snapshots = (Snapshot(1, (SOURCE_TAG,)),)
        self.edits = plan_tags(self.snapshots)

    def test_out_of_order_results_and_duplicate_confirmation(self):
        state, commands = advance(
            Idle(),
            PreviewRequested(1, (1,)),
            SnapshotRead(1, self.snapshots),
            PreviewRequested(2, (1,)),
            SnapshotRead(2, self.snapshots),
            PlanPrepared(2, self.edits, "Python"),
            PlanPrepared(1, (), "Python"),
            ApplyRequested(1, (1,)),
            ApplyRequested(2, (1,)),
            ApplyRequested(2, (1,)),
        )
        self.assertEqual(state, Applying(2, 1))
        self.assertEqual(commands, [
            ReadNotes(1, (1,)), PreparePlan(1, self.snapshots),
            ReadNotes(2, (1,)), PreparePlan(2, self.snapshots),
            WriteEdits(2, self.edits),
        ])

    def test_late_result_after_close(self):
        state = Planning(2, (1,))
        closed, commands = advance(state, CloseRequested(), PlanPrepared(2, self.edits, "Rust"))
        self.assertEqual((closed, commands), (Closed(), []))

    def test_stale_failure_does_not_replace_a_current_plan(self):
        state, commands = advance(
            Planning(2, (1,)), PlanPrepared(2, self.edits, "Python"), Failed(1, "Stale")
        )
        self.assertEqual((state, commands), (Ready(2, (1,), self.edits, "Python"), []))

    def test_write_success_and_failure_are_visible_and_retryable(self):
        for result, text in (
            (WriteFinished(2, 1), "Updated 1 notes. Use Edit > Undo to revert."),
            (Failed(2, "Preview again."), "Preview again."),
        ):
            with self.subTest(result=result):
                state, commands = advance(Applying(2, 1), result, ApplyRequested(2, (1,)))
                self.assertEqual((state, commands), (Idle(text), []))

    def test_changed_selection_invalidates_the_plan(self):
        ready = Ready(1, (1,), self.edits, "Python")
        state, command = transition(ready, ApplyRequested(1, (2,)))
        self.assertIsInstance(state, Idle)
        self.assertIn("selection changed", state.message)
        self.assertIsNone(command)

    def test_empty_plan_cannot_schedule_a_write(self):
        ready = Ready(1, (1,), (), "Python")
        self.assertEqual(transition(ready, ApplyRequested(1, (1,))), (ready, None))


class PlannerTests(unittest.TestCase):
    def test_replace_deduplicate_and_preserve_unrelated_tags(self):
        self.assertEqual(
            plan_tags((
                Snapshot(1, (SOURCE_TAG.upper(), "ääni")),
                Snapshot(2, (SOURCE_TAG, TARGET_TAG.upper(), "reading")),
                Snapshot(3, ("guİdelines_demo::legacy",)),
                Snapshot(4, (TARGET_TAG,)),
            )),
            (
                TagEdit(1, (SOURCE_TAG.upper(), "ääni"), ("ääni", TARGET_TAG)),
                TagEdit(2, (SOURCE_TAG, TARGET_TAG.upper(), "reading"), (TARGET_TAG.upper(), "reading")),
            ),
        )

    def test_repeat_is_a_no_op(self):
        edits = plan_tags((Snapshot(1, (SOURCE_TAG,)),))
        self.assertEqual(plan_tags(tuple(Snapshot(e.note_id, e.after) for e in edits)), ())
