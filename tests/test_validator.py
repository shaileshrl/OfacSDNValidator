import csv
from pathlib import Path

from validator import EXPECTED_COLUMNS, NODATA, clean_cell, validate_and_clean


def _make_row(*values: str) -> list[str]:
    assert len(values) == EXPECTED_COLUMNS
    return list(values)


def test_clean_cell_passes_ascii_through():
    assert clean_cell("HELLO") == "HELLO"


def test_clean_cell_replaces_empty_with_nodata():
    assert clean_cell("") == NODATA


def test_clean_cell_replaces_whitespace_with_nodata():
    assert clean_cell("   ") == NODATA


def test_clean_cell_strips_non_ascii():
    assert clean_cell("caf\u00e9") == "caf"


def test_clean_cell_non_ascii_only_becomes_nodata():
    assert clean_cell("\u00e9\u00e8") == NODATA


def _write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        for row in rows:
            writer.writerow(row)


def test_happy_path_writes_cleaned_rows(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    rows = [_make_row(*[f"v{i}" for i in range(EXPECTED_COLUMNS)])]
    _write_csv(src, rows)

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 1
    with dst.open("r", encoding="ascii", newline="") as fh:
        out = list(csv.reader(fh))
    assert out == rows


def test_empty_cells_become_nodata(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    row = _make_row("a", "", "c", "", "e", "f", "g", "h", "i", "j", "k", "")
    _write_csv(src, [row])

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 1
    with dst.open("r", encoding="ascii", newline="") as fh:
        out = list(csv.reader(fh))
    expected = ["a", NODATA, "c", NODATA, "e", "f", "g", "h", "i", "j", "k", NODATA]
    assert out == [expected]


def test_non_ascii_stripped(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    row = _make_row("caf\u00e9", *[f"v{i}" for i in range(1, EXPECTED_COLUMNS)])
    _write_csv(src, [row])

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 1
    with dst.open("r", encoding="ascii", newline="") as fh:
        out = list(csv.reader(fh))
    assert out[0][0] == "caf"


def test_wrong_column_count_logs_error_with_line_number(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    good = _make_row(*[f"v{i}" for i in range(EXPECTED_COLUMNS)])
    short = ["only", "three", "cols"]
    _write_csv(src, [good, short, good])

    processed, errors = validate_and_clean(src, dst)

    assert processed == 2
    assert len(errors) == 1
    assert "Line 2" in errors[0]
    assert f"expected {EXPECTED_COLUMNS} columns" in errors[0]
    assert "found 3" in errors[0]


def test_malformed_csv_logs_error(tmp_path: Path, monkeypatch):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    big_field = "x" * 200
    row = ",".join([big_field] + [f"v{i}" for i in range(1, EXPECTED_COLUMNS)])
    src.write_text(row + "\n", encoding="utf-8")

    original_limit = csv.field_size_limit(50)
    try:
        processed, errors = validate_and_clean(src, dst)
    finally:
        csv.field_size_limit(original_limit)

    assert processed == 0
    assert len(errors) == 1
    assert "Line 1" in errors[0]
    assert "malformed CSV" in errors[0]


def test_multiple_errors_all_captured(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    good = _make_row(*[f"v{i}" for i in range(EXPECTED_COLUMNS)])
    short = ["a", "b"]
    long_row = good + ["extra"]
    _write_csv(src, [good, short, good, long_row])

    processed, errors = validate_and_clean(src, dst)

    assert processed == 2
    assert len(errors) == 2
    assert "Line 2" in errors[0]
    assert "Line 4" in errors[1]


def _good_csv_row_text() -> str:
    return ",".join(f"v{i}" for i in range(EXPECTED_COLUMNS))


def test_empty_last_line_tolerated(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    src.write_text(_good_csv_row_text() + "\n\n", encoding="utf-8")

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 1


def test_end_of_file_trailer_tolerated(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    src.write_text(
        _good_csv_row_text() + "\n" + _good_csv_row_text() + "\nEND OF FILE\n",
        encoding="utf-8",
    )

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 2


def test_single_control_char_last_line_tolerated(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    src.write_text(_good_csv_row_text() + "\n\x1a\n", encoding="utf-8")

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 1


def test_only_trailing_junk_line(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    src.write_text("END OF FILE\n", encoding="utf-8")

    processed, errors = validate_and_clean(src, dst)

    assert errors == []
    assert processed == 0


def test_interior_short_row_errors_even_with_short_last_line(tmp_path: Path):
    src = tmp_path / "src.csv"
    dst = tmp_path / "dst.csv"
    src.write_text(
        _good_csv_row_text() + "\nshort,row\n" + _good_csv_row_text() + "\nEND OF FILE\n",
        encoding="utf-8",
    )

    processed, errors = validate_and_clean(src, dst)

    assert processed == 2
    assert len(errors) == 1
    assert "Line 2" in errors[0]
