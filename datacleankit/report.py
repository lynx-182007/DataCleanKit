# Author: Ubsuban
"""Step records and summary reports for DataCleanKit pipelines."""


from .contracts import CleaningError, ICleaningReport


def format_step_line(step_name, details):
    """Format a single pipeline step summary into a readable line."""
    if not details:
        return f"  - {step_name}: completed"
    detail_str = ", ".join(f"{k}={v}" for k, v in details.items())
    return f"  - {step_name}: {detail_str}"


class StepRecord:
    """Represents a single recorded cleaning or validation step."""

    def __init__(self, step_name, details=None, order=0):
        """Create a record for one step; ``order`` is its execution index."""
        if not step_name or not step_name.strip():
            raise CleaningError("Step name cannot be empty.")
        self._step_name = step_name.strip()
        self._details = dict(details) if details else {}
        self._order = order

    @property
    def step_name(self):
        """Return the step name."""
        return self._step_name

    @property
    def details(self):
        """Return a shallow copy of the step details dictionary."""
        return dict(self._details)

    @property
    def order(self):
        """Return the step execution order index."""
        return self._order

    def __repr__(self):
        """Return a readable description of the object."""
        return (
            f"StepRecord(step_name={self._step_name!r}, "
            f"order={self._order!r}, details={self._details!r})"
        )

    def __eq__(self, other):
        """Return True when both objects hold equal state."""
        if not isinstance(other, StepRecord):
            return NotImplemented
        return (
            self._step_name == other._step_name
            and self._details == other._details
            and self._order == other._order
        )

    def __lt__(self, other):
        """Order step records by execution order."""
        if not isinstance(other, StepRecord):
            return NotImplemented
        return self._order < other._order


class CleaningReport(ICleaningReport):
    """Stores step execution logs and builds/displays the cleaning summary report."""

    def __init__(self):
        """Create an empty report."""
        self._steps = []
        self._initial_rows = 0
        self._final_rows = 0
        self._warnings = []
        self._summary = ""

    @property
    def summary(self):
        """Return the generated cleaning report summary."""
        return self._summary

    @property
    def initial_rows(self):
        """Return the recorded initial row count."""
        return self._initial_rows

    @property
    def final_rows(self):
        """Return the recorded final row count."""
        return self._final_rows

    @property
    def step_records(self):
        """Return a shallow copy of recorded StepRecord objects."""
        return list(self._steps)

    def set_row_counts(self, initial_rows, final_rows):
        """Record initial and final row counts for the dataset."""
        if (
            isinstance(initial_rows, bool)
            or isinstance(final_rows, bool)
            or not isinstance(initial_rows, int)
            or not isinstance(final_rows, int)
        ):
            raise CleaningError("Row counts must be integers.")
        if initial_rows < 0 or final_rows < 0:
            raise CleaningError("Row counts cannot be negative.")
        self._initial_rows = initial_rows
        self._final_rows = final_rows

    def record_step(self, step_name, details=None):
        """Record a completed cleaning or validation step."""
        record = StepRecord(step_name=step_name, details=details, order=len(self._steps))
        self._steps.append(record)

    def add_warning(self, message):
        """Record a non-fatal warning encountered during pipeline execution."""
        if message and message.strip():
            self._warnings.append(message.strip())

    def generate_report(self):
        """Generate and store a summary of the cleaning results."""
        ordered_steps = sorted(self._steps)
        rows_removed = max(0, self._initial_rows - self._final_rows)
        lines = [
            "=== Data Cleaning Summary Report ===",
            f"Initial Rows : {self._initial_rows}",
            f"Final Rows   : {self._final_rows}",
            f"Rows Removed : {rows_removed}",
            f"Steps Run    : {len(ordered_steps)}",
            "Step Breakdown:",
        ]
        if not ordered_steps:
            lines.append("  (No steps executed)")
        else:
            for rec in ordered_steps:
                lines.append(format_step_line(rec.step_name, rec.details))

        if self._warnings:
            lines.append("Warnings:")
            for warning in self._warnings:
                lines.append(f"  * {warning}")

        self._summary = "\n".join(lines)
        return self._summary

    def display_report(self):
        """Display the generated cleaning report."""
        if not self._summary:
            self.generate_report()
        print(self._summary)
        return self._summary

    def __repr__(self):
        """Return a readable description of the object."""
        return (
            f"CleaningReport(initial_rows={self._initial_rows!r}, "
            f"final_rows={self._final_rows!r}, steps={len(self._steps)!r})"
        )

    def __eq__(self, other):
        """Return True when both objects hold equal state."""
        if not isinstance(other, CleaningReport):
            return NotImplemented
        return (
            self._initial_rows == other._initial_rows
            and self._final_rows == other._final_rows
            and self._steps == other._steps
            and self._warnings == other._warnings
            and self._summary == other._summary
        )
