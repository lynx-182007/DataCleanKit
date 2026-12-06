"""The README quick-start example must keep working."""
import pandas as pd

from datacleankit import (
    CleaningPipeline,
    DataSet,
    DuplicateRemover,
    MissingValueHandler,
)


def test_readme_quickstart():
    data = pd.DataFrame({"name": ["Ana", "Ana", "Ben"], "age": [None, None, 20]})
    pipeline = CleaningPipeline(DataSet(data))
    pipeline.add_step((MissingValueHandler(), 0))
    pipeline.add_step(DuplicateRemover())
    assert pipeline.clean_data() == [
        {"name": "Ana", "age": 0},
        {"name": "Ben", "age": 20},
    ]


def test_pipeline_drop_everything_keeps_columns():
    ds = DataSet(pd.DataFrame({"name": [None], "age": [None]}))
    pipeline = CleaningPipeline(ds)
    pipeline.add_step(MissingValueHandler())
    assert pipeline.clean_data() == []
    assert list(ds.get_data().columns) == ["name", "age"]
