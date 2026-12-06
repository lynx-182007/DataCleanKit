import pandas as pd
import pytest

from datacleankit import DataSet, DataValidationError


def test_loads_dataframe_and_returns_copy():
    frame = pd.DataFrame({"a": [1, 2]})
    ds = DataSet(frame)
    got = ds.get_data()
    got.loc[0, "a"] = 99
    assert ds.get_data().loc[0, "a"] == 1
    frame.loc[0, "a"] = 50
    assert ds.data.loc[0, "a"] == 1


def test_loads_list_of_dicts_and_keeps_types():
    ds = DataSet([{"name": "Ana", "age": 20}, {"name": "Ben", "age": None}])
    records = ds.get_records()
    assert records == [{"name": "Ana", "age": 20}, {"name": "Ben", "age": None}]
    assert isinstance(records[0]["age"], int)


def test_dataframe_nan_becomes_none_in_records():
    ds = DataSet(pd.DataFrame({"x": [1.0, float("nan")]}))
    assert ds.get_records()[1]["x"] is None


@pytest.mark.parametrize("bad", ["text", 5, {"a": 1}, [1, 2], [{"a": 1}, "x"]])
def test_rejects_invalid_data(bad):
    with pytest.raises(DataValidationError):
        DataSet(bad)


def test_rejects_dataframe_without_columns():
    with pytest.raises(DataValidationError):
        DataSet(pd.DataFrame())


def test_access_before_load_raises():
    ds = DataSet()
    with pytest.raises(DataValidationError):
        ds.get_data()
    with pytest.raises(DataValidationError):
        _ = ds.data
    with pytest.raises(DataValidationError):
        ds.get_records()


def test_update_data_replaces_and_keeps_columns_when_empty():
    ds = DataSet([{"a": 1, "b": 2}])
    ds.update_data([])
    assert len(ds) == 0
    assert list(ds.get_data().columns) == ["a", "b"]
    ds.update_data(pd.DataFrame({"z": [1]}))
    assert list(ds.get_data().columns) == ["z"]


def test_load_data_returns_self_for_chaining():
    ds = DataSet()
    assert ds.load_data([{"a": 1}]) is ds


def test_dunder_methods():
    ds = DataSet([{"a": 1}, {"a": 2}])
    assert len(ds) == 2
    assert list(ds) == [{"a": 1}, {"a": 2}]
    assert "rows=2" in repr(ds)
    assert repr(DataSet()) == "DataSet(empty)"
    assert ds == DataSet([{"a": 1}, {"a": 2}])
    assert ds != DataSet([{"a": 1}])
    assert DataSet() == DataSet()
    assert ds != "not a dataset"
    with pytest.raises(TypeError):
        hash(ds)

