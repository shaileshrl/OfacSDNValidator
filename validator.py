import csv
from pathlib import Path

EXPECTED_COLUMNS = 12
NODATA = "NODATA"


def clean_cell(value: str) -> str:
    """Strip non-ASCII chars; return NODATA if result is empty/whitespace."""
    stripped = value.encode("ascii", "ignore").decode("ascii")
    return stripped if stripped.strip() else NODATA


def validate_and_clean(src: Path, dst: Path) -> tuple[int, list[str]]:
    """Read src CSV, write cleaned rows to dst.

    Returns (rows_processed, errors). A non-empty errors list means the file
    failed structural validation.

    Tolerance: per the spec, the very last line of the file may be empty or
    contain a single invalid/special character (e.g. an OFAC "END OF FILE"
    trailer). If the last row read has fewer than EXPECTED_COLUMNS columns it
    is dropped silently rather than flagged as an error.
    """
    errors: list[str] = []
    rows_processed = 0

    with src.open("r", encoding="utf-8", newline="") as src_fh, dst.open(
        "w", encoding="ascii", newline=""
    ) as dst_fh:
        reader = csv.reader(src_fh)
        writer = csv.writer(dst_fh)

        def emit(row: list[str], line_no: int) -> None:
            nonlocal rows_processed
            if len(row) != EXPECTED_COLUMNS:
                errors.append(
                    f"Line {line_no}: expected {EXPECTED_COLUMNS} columns, found {len(row)}"
                )
                return
            cleaned = [clean_cell(cell) for cell in row]
            writer.writerow(cleaned)
            rows_processed += 1

        pending: tuple[list[str], int] | None = None
        line_no = 0
        while True:
            line_no += 1
            try:
                row = next(reader)
            except StopIteration:
                break
            except csv.Error as exc:
                errors.append(f"Line {line_no}: malformed CSV ({exc})")
                continue

            if pending is not None:
                emit(*pending)
            pending = (row, line_no)

        if pending is not None:
            row, ln = pending
            if len(row) >= EXPECTED_COLUMNS:
                emit(row, ln)
            # else: trailing junk line - drop silently per spec

    return rows_processed, errors
