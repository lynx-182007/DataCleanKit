# DataCleanKit

DataCleanKit is an object-oriented Python library for cleaning, normalizing,
deduplicating, validating, and reporting on tabular data.

## Features

- Store and update datasets with `DataSet` (pandas DataFrame).
- Detect, fill, and drop missing values with `MissingValueHandler`.
- Normalize whitespace and text casing with `TextNormalizer`.
- Remove duplicate records with `DuplicateRemover`.
- Validate record columns and value types with `SchemaValidator`.
- Coordinate operations and generate summaries with `CleaningPipeline` and `CleaningReport`.

## Requirements

- Python 3.10+
- pandas

## Installation

From the project root:

```bash
py -m pip install -e .
```

For development and testing:

```bash
py -m pip install -e ".[dev]"
```

## Quick start

```python
import pandas as pd
from DataCleanKit import DataSet, CleaningPipeline, MissingValueHandler, DuplicateRemover

data = pd.DataFrame({
    "name": ["Ana", "Ana", "Ben"],
    "age": [None, None, 20],
})
dataset = DataSet(data)
pipeline = CleaningPipeline(dataset)
pipeline.add_step((MissingValueHandler(), 0))
pipeline.add_step(DuplicateRemover())

cleaned_records = pipeline.clean_data()
print(cleaned_records)
```

The `DataSet` public interface accepts pandas DataFrames. Cleaning components
operate internally on lists of dictionaries; `CleaningPipeline` converts
between these representations.

## Run the demonstration

```bash
py examples/demo.py
```

## Run tests

```bash
py -m pip install -e ".[dev]"
py -m pytest -v
```

## Project layout

```text
DataCleanKit/
├── DataCleanKit/       # Library source
├── tests/              # Unit and integration tests
├── examples/           # Demonstration scripts
├── README.md
├── pyproject.toml
└── LICENSE
```

