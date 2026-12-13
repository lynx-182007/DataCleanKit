import pytest
from datacleankit import (
    CleaningPipeline, CleaningReport, DataSet, DuplicateRemover,
    MissingValueHandler, TextNormalizer, SchemaValidator,
    CleaningError, DataValidationError,
)


def sample_records():
    return [
        {"name": " ALICE ", "age": 20},
        {"name": "Bob", "age": None},
        {"name": "Bob", "age": None},
    ]


def test_pipeline_requires_dataset_contract():
    with pytest.raises(CleaningError):
        CleaningPipeline([{"x": 1}])


def test_pipeline_rejects_invalid_report():
    with pytest.raises(CleaningError):
        CleaningPipeline(DataSet(sample_records()), report=object())


def test_pipeline_requires_at_least_one_step():
    with pytest.raises(CleaningError):
        CleaningPipeline(DataSet(sample_records())).clean_data()


def test_pipeline_normalizes_text_and_removes_duplicates():
    ds = DataSet(sample_records())
    pipeline = CleaningPipeline(ds)
    pipeline.add_step((TextNormalizer("lower"), "normalize"))
    pipeline.add_step(DuplicateRemover())
    result = pipeline.clean_data()
    assert result == [{"name": "alice", "age": 20}, {"name": "bob", "age": None}]


def test_pipeline_fills_missing_values():
    pipeline = CleaningPipeline(DataSet(sample_records()))
    pipeline.add_step((MissingValueHandler(), 0))
    result = pipeline.clean_data()
    assert result[1]["age"] == 0


def test_pipeline_drops_missing_values_without_option():
    pipeline = CleaningPipeline(DataSet(sample_records()))
    pipeline.add_step(MissingValueHandler())
    result = pipeline.clean_data()
    assert result == [{"name": " ALICE ", "age": 20}]


def test_pipeline_validates_schema():
    pipeline = CleaningPipeline(DataSet([{"name": "Alice", "age": 20}]))
    pipeline.add_step((SchemaValidator(), {"name": str, "age": int}))
    assert pipeline.clean_data() == [{"name": "Alice", "age": 20}]


def test_pipeline_schema_error_propagates():
    pipeline = CleaningPipeline(DataSet([{"name": "Alice", "age": "20"}]))
    pipeline.add_step((SchemaValidator(), {"name": str, "age": int}))
    with pytest.raises(DataValidationError):
        pipeline.clean_data()


def test_pipeline_rejects_unsupported_step():
    pipeline = CleaningPipeline(DataSet([{"x": 1}]))
    with pytest.raises(CleaningError):
        pipeline.add_step(object())


def test_pipeline_rejects_schema_step_without_schema():
    pipeline = CleaningPipeline(DataSet([{"x": 1}]))
    pipeline.add_step(SchemaValidator())
    with pytest.raises(CleaningError):
        pipeline.clean_data()


def test_pipeline_records_steps_and_row_counts():
    report = CleaningReport()
    pipeline = CleaningPipeline(
        DataSet([{"x": 1}, {"x": 1}, {"x": 2}]), report=report
    )
    pipeline.add_step(DuplicateRemover())
    result = pipeline.clean_data()
    assert len(result) == 2
    assert report.initial_rows == 3
    assert report.final_rows == 2
    assert len(report.step_records) == 1
    assert report.step_records[0].details["delta"] == -1


def test_pipeline_executes_steps_in_order():
    report = CleaningReport()
    pipeline = CleaningPipeline(
        DataSet([{"name": " ALICE "}, {"name": "alice"}]), report=report
    )
    pipeline.add_step((TextNormalizer("lower"), "normalize"))
    pipeline.add_step(DuplicateRemover())
    assert pipeline.clean_data() == [{"name": "alice"}]
    assert [r.step_name for r in report.step_records] == [
        "TextNormalizer", "DuplicateRemover"
    ]


def test_pipeline_empty_dataset():
    pipeline = CleaningPipeline(DataSet([]))
    pipeline.add_step(DuplicateRemover())
    assert pipeline.clean_data() == []


def test_run_pipeline_displays_report(capsys):
    pipeline = CleaningPipeline(DataSet([{"x": 1}]))
    pipeline.add_step(DuplicateRemover())
    output = pipeline.run_pipeline()
    assert "Initial Rows" in output
    assert output in capsys.readouterr().out


def test_pipeline_steps_property_returns_copy():
    pipeline = CleaningPipeline(DataSet([{"x": 1}]))
    pipeline.add_step(DuplicateRemover())
    steps = pipeline.steps
    steps.clear()
    assert len(pipeline.steps) == 1


def test_pipeline_repr_and_equality():
    ds = DataSet([{"x": 1}])
    shared_report = CleaningReport()
    first = CleaningPipeline(ds, report=shared_report)
    second = CleaningPipeline(ds, report=shared_report)
    assert "CleaningPipeline" in repr(first)
    assert first == second
