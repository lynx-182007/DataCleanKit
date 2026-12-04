"""
DataCleanKit
A Python library for data cleaning and preprocessing.
"""

from .contracts import (
    IDataSet,
    IMissingValueHandler,
    ITextNormalizer,
    IDuplicateRemover,
    ISchemaValidator,
    ICleaningReport,
    ICleaningPipeline,
)

from .dataset import DataSet
from .missing_values import MissingValueHandler
from .text_normalizer import TextNormalizer
from .duplicate_remover import DuplicateRemover
from .schema_validator import SchemaValidator
from .pipeline import CleaningPipeline
from .report import CleaningReport


__all__ = [
    "IDataSet",
    "IMissingValueHandler",
    "ITextNormalizer",
    "IDuplicateRemover",
    "ISchemaValidator",
    "ICleaningReport",
    "ICleaningPipeline",
    "DataSet",
    "MissingValueHandler",
    "TextNormalizer",
    "DuplicateRemover",
    "SchemaValidator",
    "CleaningPipeline",
    "CleaningReport",
]
