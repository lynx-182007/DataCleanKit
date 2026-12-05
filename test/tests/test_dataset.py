import pandas as pd
import pytest

from dataset import DataSet
from contracts import DataValidationError


def test_load_data():
    df = pd.DataFrame({"Name": ["Ana", "John"]})
    dataset = DataSet()
    dataset.load_data(df)

    assert dataset.get_data().equals(df)


def test_get_data_before_loading():
    dataset = DataSet()

    with pytest.raises(DataValidationError):
        dataset.get_data()


def test_invalid_data():
    dataset = DataSet()

    with pytest.raises(DataValidationError):
        dataset.load_data(["Ana", "John"])


def test_update_data():
    dataset = DataSet(pd.DataFrame({"Age": [20]}))
    new_data = pd.DataFrame({"Age": [21]})

    dataset.update_data(new_data)

    assert dataset.get_data().equals(new_data)


def test_original_data_is_protected():
    df = pd.DataFrame({"Age": [20]})
    dataset = DataSet(df)

    df.loc[0, "Age"] = 30

    assert dataset.get_data().loc[0, "Age"] == 20
