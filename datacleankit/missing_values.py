
"""Missing value detection and handling for DataCleanKit."""

import math
from copy import deepcopy

from . import IMissingValueHandler, DataValidationError


class MissingValueHandler(IMissingValueHandler):
    """Detects, fills, and removes missing dataset values."""

    MISSING_STRINGS = {"", "na", "n/a", "null", "none", "nan"}

    def __init__(self):
        self.__operations = []

    @staticmethod
    def _is_missing(value):
        """Check whether a value represents missing data."""
        if value is None:
            return True

        if isinstance(value, str):
            return value.strip().lower() in MissingValueHandler.MISSING_STRINGS

        if isinstance(value, float):
            return math.isnan(value)

        return False

    @staticmethod
    def _validate_data(data):
        """Validate the dataset format."""
        if not isinstance(data, list):
            raise DataValidationError(
                "Dataset must be provided as a list."
            )

        if not all(isinstance(row, dict) for row in data):
            raise DataValidationError(
                "Each dataset record must be a dictionary."
            )

    def detect_missing(self, data):
        """Count missing values in each column."""
        self._validate_data(data)

        summary = {}

        for row in data:
            for column, value in row.items():
                if self._is_missing(value):
                    summary[column] = summary.get(column, 0) + 1

        return summary

    def fill_missing(self, data, value):
        """Replace missing values with a specified value."""
        self._validate_data(data)

        cleaned_data = deepcopy(data)
        count = 0

        for row in cleaned_data:
            for column, item in row.items():
                if self._is_missing(item):
                    row[column] = value
                    count += 1

        self.__operations.append(
            f"Filled {count} missing values"
        )

        return cleaned_data

    def drop_missing(self, data):
        """Remove records containing missing values."""
        self._validate_data(data)

        cleaned_data = [
            deepcopy(row)
            for row in data
            if not any(
                self._is_missing(value)
                for value in row.values()
            )
        ]

        removed = len(data) - len(cleaned_data)

        self.__operations.append(
            f"Removed {removed} records"
        )

        return cleaned_data

    def get_missing_summary(self, data):
        """Generate missing-value statistics."""
        summary = self.detect_missing(data)

        return {
            "missing_per_column": summary,
            "total_missing": sum(summary.values()),
            "columns_affected": len(summary)
        }

    def get_operations(self):
        """Return the history of cleaning operations."""
        return self.__operations.copy()

    def __repr__(self):
        return (
            f"MissingValueHandler("
            f"operations={len(self.__operations)})"
        )

