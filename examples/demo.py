"""Demonstration script for datacleankit."""

from datacleankitdraft import (
    CleaningPipeline,
    DataSet,
    DuplicateRemover,
    MissingValueImputer,
    SchemaValidator,
    TextNormalizer,
)


def main() -> None:
    sample_records = [
        {"user_id": 101, "full_name": "  Maria   Santos ", "city": "Cagayan de Oro", "score": 88},
        {"user_id": 101, "full_name": "maria santos", "city": "cagayan de oro", "score": 88},
        {"user_id": 102, "full_name": "  Juan Dela Cruz", "city": "", "score": None},
        {"user_id": 103, "full_name": "Ana Reyes", "city": "Davao", "score": 95},
    ]

    dataset = DataSet(rows=sample_records, name="students_raw")
    print("Initial dataset:", repr(dataset))
    print("Initial length:", len(dataset))

    pipeline = CleaningPipeline(name="student_clean_pipeline")
    pipeline.add_step(TextNormalizer(columns=["full_name", "city"]))
    pipeline.add_step(MissingValueImputer(fill_values={"city": "unknown", "score": 0}))
    pipeline.add_step(DuplicateRemover(subset=["user_id"]))
    pipeline.add_step(
        SchemaValidator(
            required_columns=["user_id", "full_name", "city", "score"],
            expected_types={"user_id": int, "score": int},
            custom_rules={"score": lambda s: isinstance(s, int) and 0 <= s <= 100},
        )
    )

    cleaned = pipeline.run(dataset)
    print("\nCleaned rows:")
    for row in cleaned:
        print(" ", row)

    print("\n" + pipeline.report.summary_text())


if __name__ == "__main__":
    main()
