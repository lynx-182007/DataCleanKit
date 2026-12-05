"""
DataCleanKit
An object-oriented Python library for data cleaning, normalization, validation, and reporting.
"""

__version__ = "0.1.0"

from .contracts import (
    CleaningError,
    DataValidationError,
    ICleaningPipeline,
    ICleaningReport,
    IDataSet,
    IDuplicateRemover,
    IMissingValueHandler,
    ISchemaValidator,
    ITextNormalizer,
)
from .dataset import DataSet
from .duplicate_remover import DuplicateRemover
from .missing_values import MissingValueHandler
from .pipeline import CleaningPipeline
from .report import CleaningReport, StepRecord, format_step_line
from .schema_validator import SchemaValidator
from .text_normalizer import (
    PunctuationTextNormalizer,
    TextNormalizer,
    TextNormalizerBatch,
)

__all__ = [
    "__version__",
    "CleaningError",
    "DataValidationError",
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
    "PunctuationTextNormalizer",
    "TextNormalizerBatch",
    "DuplicateRemover",
    "SchemaValidator",
    "CleaningPipeline",
    "CleaningReport",
    "StepRecord",
    "format_step_line",
]
