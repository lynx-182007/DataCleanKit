
import pandas as pd
from .contracts import IDataSet, DataValidationError


class DataSet(IDataSet):
    """Handles dataset storage, access, and updates."""

    def __init__(self, data=None):
        self._data = None

        if data is not None:
            self.load_data(data)

    @property
    def data(self):
        """Returns the stored dataset."""
        if self._data is None:
            raise DataValidationError("No dataset has been loaded.")

        return self._data.copy(deep=True)

    def load_data(self, data):
        """Loads a dataset into the DataSet object."""
        if not isinstance(data, pd.DataFrame):
            raise DataValidationError(
                "Dataset must be a pandas DataFrame."
            )

        if data.columns.empty:
            raise DataValidationError(
                "Dataset must contain at least one column."
            )

        self._data = data.copy(deep=True)
        return self

    def get_data(self):
        """Returns a copy of the stored dataset."""
        if self._data is None:
            raise DataValidationError("No dataset has been loaded.")

        return self._data.copy(deep=True)

    def update_data(self, data):
        """Replaces the current dataset with new data."""
        return self.load_data(data)
