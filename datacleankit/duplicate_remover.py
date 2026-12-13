# Author: Lingcong
"""Duplicate record removal for DataCleanKit."""


from .contracts import DataValidationError, IDuplicateRemover


def _freeze_value(value):
    """Convert a value into a hashable key while preserving type differences."""
    if isinstance(value, bool):
        return ("bool", value)
    if value is None:
        return ("none", None)
    if isinstance(value, (int, float, str)):
        return (type(value).__name__, value)
    if isinstance(value, dict):
        return (
            "dict",
            tuple(sorted((_freeze_value(k), _freeze_value(v)) for k, v in value.items())),
        )
    if isinstance(value, (list, tuple)):
        return (type(value).__name__, tuple(_freeze_value(item) for item in value))
    if isinstance(value, set):
        return ("set", tuple(sorted((_freeze_value(item) for item in value), key=repr)))
    return (type(value).__name__, repr(value))


class DuplicateRemover(IDuplicateRemover):
    """Removes duplicate dataset records while preserving original order."""

    def __init__(self, subset=None):
        """Create a remover; ``subset`` limits comparison to those columns."""
        self._subset = list(subset) if subset is not None else None

    @property
    def subset(self):
        """Return a copy of the subset columns (None means all columns)."""
        return None if self._subset is None else list(self._subset)

    def remove_duplicates(self, data):
        """Remove duplicate records while preserving unique records."""
        if not isinstance(data, list):
            raise DataValidationError(
                f"Expected dataset records as a list, got '{type(data).__name__}'."
            )

        seen = set()
        unique_records = []

        for idx, row in enumerate(data):
            if not isinstance(row, dict):
                raise DataValidationError(
                    f"Record at index {idx} must be a dict, got '{type(row).__name__}'."
                )

            if self._subset is not None:
                missing_cols = [col for col in self._subset if col not in row]
                if missing_cols:
                    raise DataValidationError(
                        f"Record at index {idx} is missing subset columns: {missing_cols}"
                    )
                key = tuple((col, _freeze_value(row[col])) for col in self._subset)
            else:
                key = tuple(
                    sorted((_freeze_value(k), _freeze_value(v)) for k, v in row.items())
                )

            if key not in seen:
                seen.add(key)
                unique_records.append(dict(row))

        return unique_records
