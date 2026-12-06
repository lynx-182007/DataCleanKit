"""Unit tests for the MissingValueHandler module."""

import unittest
import math

from datacleankit import MissingValueHandler
from datacleankit import DataValidationError


class TestMissingValueHandler(unittest.TestCase):

    def setUp(self):
        self.handler = MissingValueHandler()

        self.data = [
            {"Name": "Alex", "Age": 20, "Course": "Data Science"},
            {"Name": "Jamie", "Age": None, "Course": "IT"},
            {"Name": "Chris", "Age": 21, "Course": ""},
            {"Name": "Sam", "Age": math.nan, "Course": "CS"}
        ]

    def test_detect_missing(self):
        result = self.handler.detect_missing(self.data)

        self.assertEqual(result, {
            "Age": 2,
            "Course": 1
        })

    def test_fill_missing(self):
        result = self.handler.fill_missing(self.data, "Unknown")

        self.assertEqual(result[1]["Age"], "Unknown")
        self.assertEqual(result[2]["Course"], "Unknown")
        self.assertEqual(result[3]["Age"], "Unknown")

        # Check that the original data remains unchanged.
        self.assertIsNone(self.data[1]["Age"])

    def test_drop_missing(self):
        result = self.handler.drop_missing(self.data)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["Name"], "Alex")

    def test_get_missing_summary(self):
        result = self.handler.get_missing_summary(self.data)

        self.assertEqual(result["total_missing"], 3)
        self.assertEqual(result["columns_affected"], 2)
        self.assertEqual(result["missing_per_column"]["Age"], 2)

    def test_get_operations(self):
        self.handler.fill_missing(self.data, "Unknown")
        self.handler.drop_missing(self.data)

        operations = self.handler.get_operations()

        self.assertEqual(len(operations), 2)
        self.assertIn("Filled 3 missing values", operations[0])
        self.assertIn("Removed 3 records", operations[1])

    def test_invalid_dataset_type(self):
        with self.assertRaises(DataValidationError):
            self.handler.detect_missing("invalid data")

    def test_invalid_record_type(self):
        invalid_data = [
            {"Name": "Alex"},
            "invalid record"
        ]

        with self.assertRaises(DataValidationError):
            self.handler.fill_missing(invalid_data, "Unknown")

    def test_empty_dataset(self):
        self.assertEqual(self.handler.detect_missing([]), {})
        self.assertEqual(self.handler.drop_missing([]), [])

    def test_repr(self):
        result = repr(self.handler)

        self.assertIn("MissingValueHandler", result)


if __name__ == "__main__":
    unittest.main()


class TestPerColumnFill(unittest.TestCase):
    def test_fill_with_dict_only_touches_named_columns(self):
        handler = MissingValueHandler()
        data = [{"city": "", "score": None, "note": None}]
        result = handler.fill_missing(data, {"city": "unknown", "score": 0})
        self.assertEqual(result, [{"city": "unknown", "score": 0, "note": None}])
        self.assertEqual(data[0]["city"], "")  # input untouched
        self.assertEqual(handler.get_operations(), ["Filled 2 missing values"])
