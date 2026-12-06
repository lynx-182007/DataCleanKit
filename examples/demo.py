"""Demonstration script for DataCleanKit.

Run from the project root after installing the package:

    python examples/demo.py
"""

import pandas as pd

from datacleankit import (
    CleaningPipeline,
    CleaningReport,
    DataSet,
    DuplicateRemover,
    MissingValueHandler,
    SchemaValidator,
    TextNormalizer,
)


def main():
    """Clean a small student table and print the results and the report."""
    raw = pd.DataFrame(
        {
            "user_id": [101, 101, 102, 103],
            "full_name": ["  Maria   Santos ", "maria santos", "  Juan Dela Cruz", "Ana Reyes"],
            "city": ["Cagayan de Oro", "cagayan de oro", "", "Davao"],
            "score": pd.array([88, 88, None, 95], dtype="Int64"),  # nullable int
        }
    )
    dataset = DataSet(raw)
    print("Initial dataset:", dataset)
    print(raw, "\n")

    report = CleaningReport()
    pipeline = CleaningPipeline(dataset, report=report)
    pipeline.add_step((TextNormalizer("lower"), "normalize"))
    pipeline.add_step((MissingValueHandler(), {"city": "unknown", "score": 0}))  # per-column fill
    pipeline.add_step(DuplicateRemover(subset=["full_name"]))
    pipeline.add_step(
        (SchemaValidator(), {"user_id": int, "full_name": str, "city": str, "score": int})
    )

    cleaned = pipeline.clean_data()
    print("Cleaned rows:")
    for row in cleaned:
        print(" ", row)

    print()
    report.display_report()


if __name__ == "__main__":
    main()
