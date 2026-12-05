import os
import sys
import unittest

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

try:
    # Matches the main DataCleanKit repository structure (__init__.py)
    from __init__ import DataValidationError
except ImportError:
    # Matches the local DataCleanKitDraft structure (contracts.py)
    from contracts import DataValidationError

from text_normalizer import (
    PunctuationTextNormalizer,
    TextNormalizer,
    TextNormalizerBatch,
)


class TestTextNormalizer(unittest.TestCase):
    def test_default_initialization_and_trim(self):
        normalizer = TextNormalizer()
        self.assertEqual(normalizer.case_mode, "lower")
        self.assertEqual(normalizer.trim_whitespace("  Hello   World\t\n "), "Hello World")

    def test_change_case_modes(self):
        self.assertEqual(TextNormalizer("lower").change_case("HeLLo WoRLd"), "hello world")
        self.assertEqual(TextNormalizer("upper").change_case("HeLLo WoRLd"), "HELLO WORLD")
        self.assertEqual(TextNormalizer("title").change_case("hello world"), "Hello World")
        self.assertEqual(TextNormalizer("none").change_case("HeLLo WoRLd"), "HeLLo WoRLd")

    def test_normalize_text_end_to_end(self):
        normalizer = TextNormalizer(case_mode="title")
        self.assertEqual(normalizer.normalize_text("   jAnRy   kAtIpUnAn  "), "Janry Katipunan")

    def test_invalid_case_mode_raises_validation_error(self):
        with self.assertRaises(DataValidationError):
            TextNormalizer(case_mode="camel")

    def test_invalid_input_type_raises_validation_error(self):
        normalizer = TextNormalizer()
        with self.assertRaises(DataValidationError):
            normalizer.trim_whitespace(12345)  # type: ignore[arg-type]
        with self.assertRaises(DataValidationError):
            normalizer.change_case(None)  # type: ignore[arg-type]
        with self.assertRaises(DataValidationError):
            normalizer.normalize_text(["not", "a", "str"])  # type: ignore[arg-type]


class TestPunctuationTextNormalizer(unittest.TestCase):
    def test_normalize_text_strips_default_punctuation(self):
        normalizer = PunctuationTextNormalizer(case_mode="lower")
        raw = "  Hello,   World!!! How's it going?  "
        self.assertEqual(normalizer.normalize_text(raw), "hello world hows it going")

    def test_custom_punctuation_chars(self):
        normalizer = PunctuationTextNormalizer(case_mode="upper", punctuation_chars="!?.")
        self.assertEqual(normalizer.normalize_text("Hi, there!"), "HI, THERE")

    def test_invalid_input_raises_validation_error(self):
        normalizer = PunctuationTextNormalizer()
        with self.assertRaises(DataValidationError):
            normalizer.normalize_text(999)  # type: ignore[arg-type]


class TestTextNormalizerBatch(unittest.TestCase):
    def test_normalize_many_valid_list(self):
        batch = TextNormalizerBatch(TextNormalizer(case_mode="lower"))
        inputs = ["  First   Item ", "SECOND\tITEM", "  Third\nItem  "]
        self.assertEqual(
            batch.normalize_many(inputs),
            ["first item", "second item", "third item"],
        )

    def test_normalize_many_invalid_item_raises_validation_error(self):
        batch = TextNormalizerBatch(TextNormalizer())
        with self.assertRaises(DataValidationError):
            batch.normalize_many(["valid text", 42])  # type: ignore[list-item]


if __name__ == "__main__":
    unittest.main(verbosity=2)
