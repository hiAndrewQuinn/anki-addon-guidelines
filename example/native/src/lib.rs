use pyo3::prelude::*;
use pyo3::types::PyModule;

const SOURCE_TAG: &str = "guidelines_demo::legacy";
const TARGET_TAG: &str = "guidelines_demo::current";

type Snapshot = (i64, Vec<String>);
type TagEdit = (i64, Vec<String>, Vec<String>);

fn plan(snapshots: Vec<Snapshot>) -> Vec<TagEdit> {
    snapshots
        .into_iter()
        .filter_map(|(note_id, tags)| {
            if !tags.iter().any(|tag| tag.eq_ignore_ascii_case(SOURCE_TAG)) {
                return None;
            }

            let mut after: Vec<_> = tags
                .iter()
                .filter(|tag| !tag.eq_ignore_ascii_case(SOURCE_TAG))
                .cloned()
                .collect();

            if !after.iter().any(|tag| tag.eq_ignore_ascii_case(TARGET_TAG)) {
                after.push(TARGET_TAG.to_owned());
            }
            Some((note_id, tags, after))
        })
        .collect()
}

#[pyfunction]
fn plan_tags(py: Python<'_>, snapshots: Vec<Snapshot>) -> Vec<TagEdit> {
    py.detach(move || plan(snapshots))
}

#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(plan_tags, module)?)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn keeps_an_existing_destination_and_unrelated_unicode_tags() {
        let tags = vec![
            "GUIDELINES_DEMO::LEGACY".to_owned(),
            "GUIDELINES_DEMO::CURRENT".to_owned(),
            "ääni".to_owned(),
        ];
        assert_eq!(
            plan(vec![(7, tags.clone())]),
            vec![(7, tags.clone(), tags[1..].to_vec())]
        );
    }

    #[test]
    fn preserves_non_ascii_lookalikes_and_untouched_notes() {
        assert!(plan(vec![
            (1, vec!["guİdelines_demo::legacy".to_owned()]),
            (2, vec!["another".to_owned()])
        ])
        .is_empty());
    }
}
