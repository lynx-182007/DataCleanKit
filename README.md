# DataCleanKit

DataCleanKit is an object-oriented Python library for cleaning, normalizing,
deduplicating, validating, and reporting on tabular data.

## Features

- **`DataSet`** – stores data (a pandas DataFrame or a list of dicts) and hands out safe copies.
- **`MissingValueHandler`** – detect, fill (one value or per column), and drop missing values.
- **`TextNormalizer` / `PunctuationTextNormalizer`** – trim whitespace, change case, strip punctuation.
- **`DuplicateRemover`** – remove duplicate records (all columns or a subset).
- **`SchemaValidator`** – validate columns and value types against a schema.
- **`CleaningPipeline` / `CleaningReport`** – run the steps in order and summarize what changed.

## Requirements

- Python 3.10+
- pandas 2.0+

## Installation

From PyPI (once published):

```bash
pip install datacleankit
```

From the project root (development):

```bash
python -m pip install -e ".[dev]"
```

> On Windows you can use `py` instead of `python`.

## Quick start

```python
import pandas as pd
from datacleankit import (
    CleaningPipeline, DataSet, DuplicateRemover, MissingValueHandler,
)

data = pd.DataFrame({
    "name": ["Ana", "Ana", "Ben"],
    "age": [None, None, 20],
})

pipeline = CleaningPipeline(DataSet(data))
pipeline.add_step((MissingValueHandler(), 0))   # fill every missing value with 0
pipeline.add_step(DuplicateRemover())           # drop duplicate rows

print(pipeline.clean_data())
# [{'name': 'Ana', 'age': 0}, {'name': 'Ben', 'age': 20.0}]   (pandas stores the column as float)
```

`DataSet` accepts a DataFrame or a list of dictionaries. The cleaning
components work on lists of dictionaries; `CleaningPipeline` converts between
the two for you (missing values become `None`).

### Pipeline steps

`add_step` takes a component, or a `(component, option)` tuple:

| Component | Option | Meaning |
|---|---|---|
| `MissingValueHandler` | *(none)* | drop rows with missing values |
| `MissingValueHandler` | a value, or `{column: value}` | fill missing values |
| `TextNormalizer` | `"trim"`, `"case"` or `"normalize"` (default) | what to apply to string values |
| `DuplicateRemover` | – | remove duplicates |
| `SchemaValidator` | `{column: type}` (required) | validate columns and types |

### Using a component on its own

```python
from datacleankit import TextNormalizer, PunctuationTextNormalizer

TextNormalizer("title").normalize_text("  hello   WORLD ")        # 'Hello World'
PunctuationTextNormalizer().normalize_text("Hi, there!!")          # 'hi there'
```

### Reports

```python
from datacleankit import CleaningReport
report = CleaningReport()
CleaningPipeline(DataSet(data), report=report).add_step(DuplicateRemover()).run_pipeline()
```

> Tip: pandas turns integer columns that contain missing values into floats.
> If a schema expects `int`, use a nullable integer column
> (`pd.array([1, None], dtype="Int64")`) – see `examples/demo.py`.

## Object-oriented design

| Concept | Where |
|---|---|
| Classes | `DataSet`, `MissingValueHandler`, `TextNormalizer`, `DuplicateRemover`, `SchemaValidator`, `CleaningPipeline`, `CleaningReport`, `StepRecord` |
| Encapsulation | private/protected attributes with properties (`DataSet.data`, `TextNormalizer.case_mode`, `DuplicateRemover.subset`, `CleaningReport.step_records`) |
| Inheritance | every component implements an abstract contract in `contracts.py`; `PunctuationTextNormalizer(TextNormalizer)` |
| Polymorphism | `PunctuationTextNormalizer.normalize_text` overrides the parent; the pipeline treats all components through their contracts |
| Dunder methods | `__repr__`, `__eq__`, `__lt__`, `__len__`, `__iter__` |
| Composition | `CleaningPipeline` contains a `DataSet`, a `CleaningReport` and its steps |

A class diagram is in [`docs/UML.md`](docs/UML.md).

## Run the demonstration

```bash
python examples/demo.py
```

## Run tests

```bash
python -m pip install -e ".[dev]"
python -m pytest -v
```

## Project layout

```text
DataCleanKit/
├── datacleankit/       # Library source
├── tests/              # Unit and integration tests
├── examples/           # Demonstration scripts
├── docs/               # UML class diagram
├── .github/workflows/  # Continuous integration
├── README.md
├── CHANGELOG.md
├── pyproject.toml
└── LICENSE
```

Other team members: add your name and the part you built.

## License

MIT – see [LICENSE](LICENSE).
