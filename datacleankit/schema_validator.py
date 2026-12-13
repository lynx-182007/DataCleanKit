# Author: Lingcong
"""Column and type validation for DataCleanKit."""


from .contracts import DataValidationError, ISchemaValidator


class SchemaValidator(ISchemaValidator):
    """Validates dataset structure (columns) and value types against a schema."""

    def validate_columns(self, data, schema):
        """Check whether dataset columns match the expected schema."""
        self._validate_inputs(data, schema)

        expected_cols = set(schema.keys())
        for idx, row in enumerate(data):
            actual_cols = set(row.keys())
            missing = sorted(expected_cols - actual_cols)
            extra = sorted(actual_cols - expected_cols)
            if missing or extra:
                raise DataValidationError(
                    f"Row {idx} column mismatch. Missing: {missing}, Extra: {extra}."
                )

        return True

    def validate_types(self, data, schema):
        """Check whether dataset values match the expected data types."""
        self._validate_inputs(data, schema)

        for idx, row in enumerate(data):
            for col, expected_type in schema.items():
                if col not in row:
                    raise DataValidationError(
                        f"Row {idx} is missing expected column '{col}'."
                    )

                val = row[col]
                if val is None:
                    if expected_type is type(None) or (
                        isinstance(expected_type, tuple) and type(None) in expected_type
                    ):
                        continue
                    raise DataValidationError(
                        f"Row {idx}, column '{col}' has missing/None value; "
                        f"expected {expected_type}."
                    )

                if expected_type is int or (
                    isinstance(expected_type, tuple)
                    and int in expected_type
                    and bool not in expected_type
                ):
                    is_valid = isinstance(val, int) and not isinstance(val, bool)
                else:
                    is_valid = isinstance(val, expected_type)

                if not is_valid:
                    raise DataValidationError(
                        f"Row {idx}, column '{col}' expected {expected_type}, "
                        f"got '{type(val).__name__}' ({val!r})."
                    )

        return True

    @staticmethod
    def _validate_inputs(data, schema):
        """Check that data is a list of dicts and schema is a non-empty dict."""
        if not isinstance(data, list):
            raise DataValidationError(
                f"Expected dataset records as a list, got '{type(data).__name__}'."
            )
        if not isinstance(schema, dict) or not schema:
            raise DataValidationError("Schema must be a non-empty dict of {column: type}.")
        for idx, row in enumerate(data):
            if not isinstance(row, dict):
                raise DataValidationError(
                    f"Record at index {idx} must be a dict, got '{type(row).__name__}'."
                )
