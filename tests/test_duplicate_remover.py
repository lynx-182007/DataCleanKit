import pytest
from datacleankit import DuplicateRemover, DataValidationError


def test_removes_exact_duplicates_preserving_order():
    data = [{"x": 1}, {"x": 1}, {"x": 2}]
    assert DuplicateRemover().remove_duplicates(data) == [{"x": 1}, {"x": 2}]


def test_subset_duplicate_removal():
    data = [{"id": 1, "name": "A"}, {"id": 1, "name": "B"}, {"id": 2, "name": "C"}]
    assert DuplicateRemover(subset=["id"]).remove_duplicates(data) == [
        {"id": 1, "name": "A"}, {"id": 2, "name": "C"}
    ]


def test_nested_values_supported():
    data = [{"x": [1, {"a": 2}]}, {"x": [1, {"a": 2}]}]
    assert len(DuplicateRemover().remove_duplicates(data)) == 1


def test_subset_missing_column_raises():
    with pytest.raises(DataValidationError):
        DuplicateRemover(subset=["missing"]).remove_duplicates([{"x": 1}])


@pytest.mark.parametrize("bad_data", [None, {}, [1], [{"x": 1}, "bad"]])
def test_invalid_data_raises(bad_data):
    with pytest.raises(DataValidationError):
        DuplicateRemover().remove_duplicates(bad_data)


def test_input_is_not_modified():
    data = [{"x": 1}, {"x": 1}]
    DuplicateRemover().remove_duplicates(data)
    assert len(data) == 2
