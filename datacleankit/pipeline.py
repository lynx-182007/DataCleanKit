# Author: Ubsuban
"""Cleaning pipeline that coordinates the DataCleanKit components."""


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
from .report import CleaningReport


def _apply_step(step_item, current_data):
    """Execute one step against ``current_data`` (a list of dict records).

    ``step_item`` is a component, or a ``(component, option)`` tuple where the
    option is a fill value (missing values), ``"trim"``/``"case"``/``"normalize"``
    (text) or a schema dict (validator).

    Returns:
        ``(step_name, updated_data)``.

    Raises:
        CleaningError: If the component type is unsupported.
    """
    if isinstance(step_item, tuple) and len(step_item) == 2:
        component, option = step_item
    else:
        component, option = step_item, None

    step_name = component.__class__.__name__

    if isinstance(component, IMissingValueHandler):
        if option is not None:
            return step_name, component.fill_missing(current_data, option)
        return step_name, component.drop_missing(current_data)

    if isinstance(component, ITextNormalizer):
        updated_rows = []
        for row in current_data:
            if not isinstance(row, dict):
                raise CleaningError(
                    f"Text normalization expects dict rows, got '{type(row).__name__}'."
                )
            new_row = {}
            for key, val in row.items():
                if isinstance(val, str):
                    if option == "trim":
                        new_row[key] = component.trim_whitespace(val)
                    elif option == "case":
                        new_row[key] = component.change_case(val)
                    else:
                        new_row[key] = component.normalize_text(val)
                else:
                    new_row[key] = val
            updated_rows.append(new_row)
        return step_name, updated_rows

    if isinstance(component, IDuplicateRemover):
        return step_name, component.remove_duplicates(current_data)

    if isinstance(component, ISchemaValidator):
        if option is None:
            raise CleaningError(f"{step_name} requires a schema definition.")
        component.validate_columns(current_data, option)
        component.validate_types(current_data, option)
        return step_name, current_data

    raise CleaningError(
        f"Unsupported pipeline component '{step_name}': must implement a valid contract."
    )


class CleaningPipeline(ICleaningPipeline):
    """Coordinates modular cleaning and validation components over an IDataSet."""

    def __init__(self, dataset, report=None, steps=None):
        """Create a pipeline for ``dataset`` with an optional report and initial steps."""
        if not isinstance(dataset, IDataSet):
            raise CleaningError("Pipeline dataset must implement IDataSet.")
        if report is not None and not isinstance(report, ICleaningReport):
            raise CleaningError("Pipeline report must implement ICleaningReport.")
        self._dataset = dataset
        self._report = report if report is not None else CleaningReport()
        self._steps = []
        if steps:
            for item in steps:
                self.add_step(item)

    @property
    def dataset(self):
        """Return the dataset instance managed by the pipeline."""
        return self._dataset

    @property
    def report(self):
        """Return the active ICleaningReport instance."""
        return self._report

    @property
    def steps(self):
        """Return a shallow copy of registered pipeline steps."""
        return list(self._steps)

    def add_step(self, step_item):
        """Register a cleaning or validation component (or (component, config) tuple)."""
        component = (
            step_item[0]
            if isinstance(step_item, tuple) and len(step_item) == 2
            else step_item
        )
        if not isinstance(
            component,
            (IMissingValueHandler, ITextNormalizer, IDuplicateRemover, ISchemaValidator),
        ):
            raise CleaningError(
                f"Unsupported pipeline component '{component.__class__.__name__}'."
            )
        self._steps.append(step_item)
        return self

    def clean_data(self):
        """
        Execute the required cleaning and validation operations.

        Raises:
            CleaningError: If a cleaning or pipeline operation fails.
        """
        if not self._steps:
            raise CleaningError("Cannot run an empty pipeline. Add at least one step.")

        current_data = self._dataset.get_records()
        initial_rows = len(current_data)

        try:
            for step_item in self._steps:
                before_count = len(current_data)
                step_name, updated_data = _apply_step(step_item, current_data)
                self._dataset.update_data(updated_data)
                current_data = self._dataset.get_records()
                after_count = len(current_data)
                if hasattr(self._report, "record_step"):
                    self._report.record_step(
                        step_name,
                        {
                            "rows_before": before_count,
                            "rows_after": after_count,
                            "delta": after_count - before_count,
                        },
                    )
        except DataValidationError:
            raise
        except CleaningError:
            raise
        except Exception as exc:
            raise CleaningError(f"Pipeline failed during execution: {exc}") from exc

        if hasattr(self._report, "set_row_counts"):
            self._report.set_row_counts(initial_rows, len(current_data))
        self._report.generate_report()
        return current_data

    def run_pipeline(self):
        """Run the complete cleaning pipeline and display its report."""
        self.clean_data()
        return self._report.display_report()

    def __repr__(self):
        """Return a readable description of the object."""
        return (
            f"CleaningPipeline(dataset={self._dataset.__class__.__name__!r}, "
            f"steps={len(self._steps)!r}, report={self._report.__class__.__name__!r})"
        )

    def __eq__(self, other):
        """Return True when both objects hold equal state."""
        if not isinstance(other, CleaningPipeline):
            return NotImplemented
        return (
            self._dataset == other._dataset
            and self._steps == other._steps
            and self._report == other._report
        )
