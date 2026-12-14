# DataCleanKit

DataCleanKit is an object-oriented Python library for cleaning, normalizing, deduplicating, validating, and reporting on tabular data.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![PyPI version](https://img.shields.io/pypi/v/datacleankit?color=orange)](https://pypi.org/project/datacleankit/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-unittest-brightgreen)](tests)
[![Code style: PEP 8](https://img.shields.io/badge/code%20style-PEP%208-lightgrey)](https://peps.python.org/pep-0008/)

## Features

| Class / Component | Description |
|---|---|
| **`DataSet`** | Stores data (a pandas DataFrame or a list of dictionaries) and provides safe copies. |
| **`MissingValueHandler`** | Detects, fills (using one value or per-column values), and drops missing values. |
| **`TextNormalizer` / `PunctuationTextNormalizer`** | Trims whitespace, changes text case, and removes punctuation. |
| **`DuplicateRemover`** | Removes duplicate records across all columns or a selected subset. |
| **`SchemaValidator`** | Validates columns and value types against a defined schema. |
| **`CleaningPipeline` / `CleaningReport`** | Executes cleaning steps in order and summarizes the changes made. |

## Requirements

- Python 3.10+
- pandas 2.0+

## Installation

**From PyPI:**

```bash
pip install datacleankit
```

**From the project root (main branch):**

```bash
python -m pip install -e .
```

> On Windows, you can use `py` instead of `python`.

## Usage

DataCleanKit provides reusable classes for cleaning and preprocessing tabular data. Users can apply individual components or combine them using `CleaningPipeline` to perform multiple cleaning operations in sequence.

### 1. Quick Start

The following example demonstrates how to initialize a dataset, fill missing values, remove duplicates, and execute a cleaning pipeline.

```python
import pandas as pd

from datacleankit import (
    CleaningPipeline,
    DataSet,
    DuplicateRemover,
    MissingValueHandler,
)

# Create a sample dataset
data = pd.DataFrame({
    "name": ["Ana", "Ana", "Ben"],
    "age": [None, None, 20],
})

# Initialize the pipeline
pipeline = CleaningPipeline(DataSet(data))

# Add cleaning steps
pipeline.add_step((MissingValueHandler(), 0))
pipeline.add_step(DuplicateRemover())

# Execute the cleaning process
print(pipeline.clean_data())
```

**Output:**

```text
[{'name': 'Ana', 'age': 0}, {'name': 'Ben', 'age': 20.0}]
```

`DataSet` accepts a DataFrame or a list of dictionaries. The cleaning components work on lists of dictionaries; `CleaningPipeline` converts between the two for you (missing values become `None`).

### 2. Working with DataSet

The `DataSet` class stores the dataset and provides methods for accessing and updating records.

```python
dataset = DataSet(data)

# Access the dataset
print(dataset.get_data())

# Get records as a list of dictionaries
print(dataset.get_records())
```

### 3. Handling Missing Values

The `MissingValueHandler` class detects, fills, and removes missing values.

```python
handler = MissingValueHandler()

# Detect missing values
print(handler.detect_missing(data.to_dict("records")))

# Fill missing values
cleaned_data = handler.fill_missing(
    data.to_dict("records"),
    0
)

print(cleaned_data)
```

### 4. Normalizing Text

The `TextNormalizer` class trims whitespace and standardizes text formatting. The `PunctuationTextNormalizer` subclass also removes punctuation.

```python
# Standard text normalization
normalizer = TextNormalizer("title")

print(normalizer.normalize_text("  hello   WORLD "))

# Punctuation normalization
punctuation_normalizer = PunctuationTextNormalizer()

print(punctuation_normalizer.normalize_text("Hi, there!!"))
```

### 5. Removing Duplicate Records

The `DuplicateRemover` class removes duplicate records from a dataset. It can also use a selected subset of columns.

```python
remover = DuplicateRemover()

unique_data = remover.remove_duplicates(
    data.to_dict("records")
)

print(unique_data)
```

### 6. Validating the Data Schema

The `SchemaValidator` class checks whether the dataset contains the required columns and whether their values match the expected data types.

```python
validator = SchemaValidator()

# Define the expected schema
schema = {
    "name": str,
    "age": int
}

# Validate columns and data types
validator.validate_columns(
    data.to_dict("records"), schema
)

validator.validate_types(
    data.to_dict("records"), schema
)
```

### 7. Using the CleaningPipeline

The `CleaningPipeline` class combines different cleaning components and executes them in sequence.

```python
pipeline = CleaningPipeline(DataSet(data))

# Add cleaning steps
pipeline.add_step((MissingValueHandler(), 0))
pipeline.add_step((TextNormalizer(), "normalize"))
pipeline.add_step(DuplicateRemover())

# Execute the cleaning process
cleaned_data = pipeline.clean_data()

print(cleaned_data)
```

### 8. Generating a Cleaning Report

The `CleaningReport` class records and summarizes the cleaning operations performed by the pipeline.

```python
report = CleaningReport()

# Attach the report to the pipeline
pipeline = CleaningPipeline(
    DataSet(data),
    report=report
)

# Add a cleaning step
pipeline.add_step(DuplicateRemover())

# Run the pipeline
pipeline.run_pipeline()

# Generate and display the report
print(report.generate_report())
report.display_report()
```

### Pipeline Steps

`add_step()` takes a component or a `(component, option)` tuple.

| Component | Option | Meaning |
|---|---|---|
| `MissingValueHandler` | *(none)* | Drops rows with missing values. |
| `MissingValueHandler` | A value or `{column: value}` | Fills missing values. |
| `TextNormalizer` | `"trim"`, `"case"`, or `"normalize"` (default) | Specifies which text normalization operation to apply. |
| `DuplicateRemover` | – | Removes duplicate records. |
| `SchemaValidator` | `{column: type}` (required) | Validates columns and data types. |

> **Tip:** pandas converts integer columns containing missing values into floating-point columns. If a schema expects `int`, use a nullable integer column such as `pd.array([1, None], dtype="Int64")`. See `examples/demo.py`.

## Object-Oriented Design

DataCleanKit applies object-oriented programming principles to organize its data-cleaning components into reusable and maintainable classes.

| Concept | Implementation |
|---|---|
| **Classes** | `DataSet`, `MissingValueHandler`, `TextNormalizer`, `DuplicateRemover`, `SchemaValidator`, `CleaningPipeline`, `CleaningReport`, and `StepRecord`. |
| **Encapsulation** | Private and protected attributes with properties, such as `DataSet.data`, `TextNormalizer.case_mode`, `DuplicateRemover.subset`, and `CleaningReport.step_records`. |
| **Inheritance** | Components implement abstract contracts in `contracts.py`; `PunctuationTextNormalizer` inherits from `TextNormalizer`. |
| **Polymorphism** | `PunctuationTextNormalizer.normalize_text()` overrides the parent method, while the pipeline works with components through their contracts. |
| **Dunder Methods** | Special methods such as `__repr__`, `__eq__`, `__lt__`, `__len__`, and `__iter__`. |
| **Composition** | `CleaningPipeline` contains a `DataSet`, a `CleaningReport`, and its cleaning steps. |

## Run the Demonstration

To see the different components working together, run the demonstration script included in the project:

```bash
python examples/demo.py
```

## Run Tests

Install the project and run the test suite:

```bash
python -m pip install -e .
python -m pytest -v
```

## Project Layout

```text
DataCleanKit/
├── datacleankit/       # Library source
├── tests/              # Unit and integration tests
├── examples/           # Demonstration scripts
├── README.md
├── pyproject.toml
└── LICENSE
```

## Class Diagram

```mermaid
%%{init: {
  'theme': 'base',
  'flowchart': {
    'curve': 'linear'
  },
  'themeVariables': {
    'primaryColor': '#DCEBFF',
    'primaryTextColor': '#163A63',
    'primaryBorderColor': '#3674B5',
    'lineColor': '#3674B5',
    'secondaryColor': '#EAF3FF',
    'tertiaryColor': '#F4F8FF',
    'background': '#FFFFFF',
    'fontFamily': 'Arial'
  }
}}%%

classDiagram
direction LR

%% CUSTOM EXCEPTIONS

class CleaningError {
    <<exception>>
}

class DataValidationError {
    <<exception>>
}

CleaningError <|-- DataValidationError : inherits

%% ABSTRACT INTERFACES

class IDataSet {
    <<interface>>
    +data
    +load_data(data)
    +get_data()
    +get_records()
    +update_data(data)
}

class IMissingValueHandler {
    <<interface>>
    +fill_missing(data, value)
    +drop_missing(data)
}

class ITextNormalizer {
    <<interface>>
    +trim_whitespace(text)
    +change_case(text)
    +normalize_text(text)
}

class IDuplicateRemover {
    <<interface>>
    +remove_duplicates(data)
}

class ISchemaValidator {
    <<interface>>
    +validate_columns(data, schema)
    +validate_types(data, schema)
}

class ICleaningPipeline {
    <<interface>>
    +dataset
    +clean_data()
    +run_pipeline()
}

class ICleaningReport {
    <<interface>>
    +summary
    +generate_report()
    +display_report()
}

%% MAIN CONCRETE CLASSES

class DataSet {
    -_data
    +data
    +load_data(data)
    +get_data()
    +get_records()
    +update_data(data)
}

class CleaningPipeline {
    -_dataset
    -_report
    -_steps
    +dataset
    +report
    +steps
    +add_step(step_item)
    +clean_data()
    +run_pipeline()
}

class MissingValueHandler {
    -__operations
    +detect_missing(data)
    +fill_missing(data, value)
    +drop_missing(data)
    +get_missing_summary(data)
    +get_operations()
}

class TextNormalizer {
    -_case_mode
    +case_mode
    +trim_whitespace(text)
    +change_case(text)
    +normalize_text(text)
}

class PunctuationTextNormalizer {
    +normalize_text(text)
}

class DuplicateRemover {
    -_subset
    +subset
    +remove_duplicates(data)
}

class SchemaValidator {
    +validate_columns(data, schema)
    +validate_types(data, schema)
}

class CleaningReport {
    -_steps
    -_initial_rows
    -_final_rows
    -_warnings
    -_summary
    +summary
    +initial_rows
    +final_rows
    +step_records
    +set_row_counts(initial_rows, final_rows)
    +record_step(step_name, details)
    +add_warning(message)
    +generate_report()
    +display_report()
}

%% SUPPORTING CLASS

class StepRecord {
    -_step_name
    -_details
    -_order
    +step_name
    +details
    +order
}

%% INTERFACE IMPLEMENTATION

IDataSet <|.. DataSet : implements
IMissingValueHandler <|.. MissingValueHandler : implements
ITextNormalizer <|.. TextNormalizer : implements
IDuplicateRemover <|.. DuplicateRemover : implements
ISchemaValidator <|.. SchemaValidator : implements
ICleaningPipeline <|.. CleaningPipeline : implements
ICleaningReport <|.. CleaningReport : implements

%% INHERITANCE

TextNormalizer <|-- PunctuationTextNormalizer : extends

%% PIPELINE RELATIONSHIPS

CleaningPipeline --> DataSet : manages
CleaningPipeline --> CleaningReport : uses
CleaningPipeline ..> IMissingValueHandler : uses
CleaningPipeline ..> ITextNormalizer : uses
CleaningPipeline ..> IDuplicateRemover : uses
CleaningPipeline ..> ISchemaValidator : uses

%% COMPOSITION

CleaningReport *-- StepRecord : contains
```

## Authors

| DS2C - G6 |
|:---|
| Eduria |
| Katipunan |
| Lingcong |
| Macaranas |
| Ubsuban |

## License

MIT – see [LICENSE](LICENSE).
