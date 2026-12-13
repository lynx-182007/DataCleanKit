import pytest
from datacleankit import SchemaValidator, DataValidationError


def test_valid_columns_and_types():
    data = [{"name": "Alice", "age": 20}]
    schema = {"name": str, "age": int}
    validator = SchemaValidator()
    assert validator.validate_columns(data, schema) is True
    assert validator.validate_types(data, schema) is True


def test_missing_column_raises():
    with pytest.raises(DataValidationError):
        SchemaValidator().validate_columns([{"name": "Alice"}], {"name": str, "age": int})


def test_extra_column_raises():
    with pytest.raises(DataValidationError):
        SchemaValidator().validate_columns(
            [{"name": "Alice", "age": 20, "city": "CDO"}],
            {"name": str, "age": int},
        )


def test_wrong_type_raises():
    with pytest.raises(DataValidationError):
        SchemaValidator().validate_types([{"age": "20"}], {"age": int})


def test_bool_is_not_accepted_as_int():
    with pytest.raises(DataValidationError):
        SchemaValidator().validate_types([{"age": True}], {"age": int})


def test_optional_none_type():
    assert SchemaValidator().validate_types(
        [{"age": None}], {"age": (int, type(None))}
    )


@pytest.mark.parametrize("data,schema", [
    (None, {"x": int}),
    ([{"x": 1}], {}),
    ([1], {"x": int}),
])
def test_invalid_inputs(data, schema):
    with pytest.raises(DataValidationError):
        SchemaValidator().validate_columns(data, schema)
