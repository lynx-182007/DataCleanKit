import pytest
from datacleankit import CleaningReport, StepRecord, CleaningError, format_step_line


def test_format_step_line_without_details():
    assert format_step_line("Normalize", {}) == "  - Normalize: completed"


def test_format_step_line_with_details():
    assert format_step_line("Remove", {"removed": 2}) == "  - Remove: removed=2"


def test_step_record_strips_name_and_copies_details():
    details = {"rows": 5}
    record = StepRecord("  Clean  ", details, 1)
    details["rows"] = 9
    assert record.step_name == "Clean"
    assert record.details == {"rows": 5}


def test_step_record_rejects_empty_name():
    with pytest.raises(CleaningError):
        StepRecord("   ")


def test_step_record_comparison_and_repr():
    first = StepRecord("First", order=0)
    second = StepRecord("Second", order=1)
    assert first < second
    assert first == StepRecord("First", order=0)
    assert "StepRecord" in repr(first)


def test_row_counts_and_report_generation():
    report = CleaningReport()
    report.set_row_counts(10, 7)
    report.record_step("Remove Duplicates", {"delta": -3})
    summary = report.generate_report()
    assert "Initial Rows : 10" in summary
    assert "Final Rows   : 7" in summary
    assert "Rows Removed : 3" in summary
    assert "Steps Run    : 1" in summary
    assert "Remove Duplicates" in summary


@pytest.mark.parametrize("initial,final", [
    (-1, 0), (0, -1), (1.5, 1), (True, 1), ("2", 1),
])
def test_invalid_row_counts_raise(initial, final):
    with pytest.raises(CleaningError):
        CleaningReport().set_row_counts(initial, final)


def test_invalid_row_counts_do_not_change_previous_values():
    report = CleaningReport()
    report.set_row_counts(10, 8)
    with pytest.raises(CleaningError):
        report.set_row_counts(-1, 2)
    assert report.initial_rows == 10
    assert report.final_rows == 8


def test_multiple_warnings_are_included():
    report = CleaningReport()
    report.add_warning("First warning")
    report.add_warning("Second warning")
    summary = report.generate_report()
    assert "First warning" in summary
    assert "Second warning" in summary


def test_step_records_returns_list_copy():
    report = CleaningReport()
    report.record_step("Normalize")
    records = report.step_records
    records.clear()
    assert len(report.step_records) == 1


def test_rows_removed_never_negative():
    report = CleaningReport()
    report.set_row_counts(5, 7)
    assert "Rows Removed : 0" in report.generate_report()


def test_display_report_prints_and_returns(capsys):
    report = CleaningReport()
    report.set_row_counts(2, 2)
    returned = report.display_report()
    assert returned == report.summary
    assert returned in capsys.readouterr().out


def test_empty_report_has_no_steps_message():
    assert "(No steps executed)" in CleaningReport().generate_report()
