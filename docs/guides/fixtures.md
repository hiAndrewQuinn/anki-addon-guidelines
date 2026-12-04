# Shared fixture collections

> Reproduce bugs with small synthetic decks and record an expected result for each case.

Import these decks into disposable profiles. They contain generated content and no user review history. Point bug reports and verification scripts at a fixture tag and an expected result.

## Download the collections

| Deck | Use |
| --- | --- |
| [Tag Normalizer](../downloads/guidelines_demo.apkg) | Five notes covering legacy tags, an existing destination, unrelated tags, and stale preview conflict tests. |
| [Offline Pronunciation](../downloads/guidelines_pronunciation.apkg) | Two notes comparing add-on-owned preview audio with portable collection media. |
| [Edge Cases](../downloads/guidelines_edge_cases.apkg) | Note type boundaries, Unicode, missing media, and a large selection. |

## Check the edge cases

| Search tag | Expected behavior |
| --- | --- |
| `guidelines_edge::cloze` | Select both cloze cards and expect one note in note-level operations. |
| `guidelines_edge::reversed` | Select both card directions and expect one note. |
| `guidelines_edge::missing` | Import succeeds. A check for media detects the deliberately missing sound. The note includes the Unicode tag `ääni::日本語`. |
| `guidelines_edge::renamed` | The copied note type has a field named `Term` in place of `Front`. A tool that expects a specific field handles its absence explicitly. |
| `guidelines_edge::large` | The tag matches 1,001 distinct notes. The worked add-on rejects a preview of the entire set and asks for a smaller selection. |

## Use them in automated checks

Import into a temporary collection, assert the counts and schema, then exercise the feature and confirm the same invariants afterward. Use the same input for a UI test where selection and focus matter. Keep the fixture version with the expected results so a future deck edit does not silently change the test.

[Fixture builder](https://github.com/hiAndrewQuinn/anki-addon-guidelines/blob/main/example/build_followups.py) · [Failure case studies](../case-studies/failure-cases.md)
