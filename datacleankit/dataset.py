# Author: Althea Eduria
"""Dataset storage for DataCleanKit."""

import pandas as pd

from .contracts import DataValidationError, IDataSet


class DataSet(IDataSet):
    """Stores tabular data and hands out safe copies of it.

    The data is held internally as a pandas DataFrame. It can be loaded from
    either a DataFrame or a list of dictionaries (one dictionary per row).
    """

    def __init__(self, data=None):
        """Create a dataset, optionally loading ``data`` straight away."""
        self._data = None

        if data is not None:
            self.load_data(data)

    @property
    def data(self):
        """Return a copy of the stored DataFrame."""
        return self.get_data()

    def load_data(self, data):
        """Load a DataFrame or a list of dict records into the dataset.

        Args:
            data: A ``pandas.DataFrame`` with at least one column, or a list
                of dictionaries (an empty list is allowed).

        Returns:
            The dataset itself, so calls can be chained.

        Raises:
            DataValidationError: If ``data`` has an unsupported format.
        """
        if isinstance(data, pd.DataFrame):
            if data.columns.empty:
                raise DataValidationError(
                    "Dataset must contain at least one column."
                )
            self._data = data.copy(deep=True)
            return self

        if isinstance(data, list):
            if not all(isinstance(row, dict) for row in data):
                raise DataValidationError(
                    "Each dataset record must be a dictionary."
                )
            # dtype=object keeps ints as ints and None as None.
            self._data = pd.DataFrame(data, dtype=object)
            return self

        raise DataValidationError(
            "Dataset must be a pandas DataFrame or a list of dictionaries."
        )

    def get_data(self):
        """Return a copy of the stored DataFrame.

        Raises:
            DataValidationError: If no dataset has been loaded.
        """
        if self._data is None:
            raise DataValidationError("No dataset has been loaded.")

        return self._data.copy(deep=True)

    def get_records(self):
        """Return the data as a list of dictionaries (missing values -> None).

        Raises:
            DataValidationError: If no dataset has been loaded.
        """
        frame = self.get_data().astype(object)
        frame = frame.where(frame.notna(), None)
        return frame.to_dict("records")

    def update_data(self, data):
        """Replace the stored data with new data (same formats as load_data).

        When a list of records is given and the dataset already has columns,
        those columns are kept, so a list that became empty does not lose the
        table structure.
        """
        if isinstance(data, list) and self._data is not None:
            if not all(isinstance(row, dict) for row in data):
                raise DataValidationError(
                    "Each dataset record must be a dictionary."
                )
            columns = list(self._data.columns)
            for row in data:
                for key in row:
                    if key not in columns:
                        columns.append(key)
            if columns:
                self._data = pd.DataFrame(data, columns=columns, dtype=object)
                return self

        return self.load_data(data)

    def __len__(self):
        """Return the number of rows (0 if nothing is loaded)."""
        return 0 if self._data is None else len(self._data)

    def __iter__(self):
        """Iterate over the rows as dictionaries."""
        return iter(self.get_records())

    def __eq__(self, other):
        """Datasets are equal when their stored tables are equal."""
        if not isinstance(other, DataSet):
            return NotImplemented
        if self._data is None or other._data is None:
            return self._data is None and other._data is None
        return self._data.equals(other._data)

    __hash__ = None  # mutable container with value equality: not hashable

    def __repr__(self):
        """Return a short description of the dataset."""
        if self._data is None:
            return "DataSet(empty)"
        rows, cols = self._data.shape
        return f"DataSet(rows={rows}, columns={cols})"
