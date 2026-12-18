"""Step 01 – read the input variables without altering them.

The input is an Excel workbook (``.xlsx``). Its first sheet must have exactly
these four column headers in the first row, in this order::

    variable | label | description | unit

* ``variable``    – the variable (field) name. Required in every row.
* ``label``       – the question or caption shown to whoever fills in the form.
* ``description`` – any extra explanation of the variable.
* ``unit``        – the unit of measurement (kg, %, días …).

Only ``variable`` must be filled in; the other cells may be left empty.
Completely empty rows are skipped. A ready-to-fill example is in
``templates/input_template.xlsx``.
"""

from dataclasses import dataclass
from pathlib import Path

from openpyxl import load_workbook

HEADERS = ("variable", "label", "description", "unit")
EXPECTED = " | ".join(HEADERS)


class InputFormatError(ValueError):
    """The input workbook does not follow the required four-column format."""


@dataclass(frozen=True, slots=True)
class SourceRow:
    """One input variable. ``row_number`` is the Excel row it came from."""

    row_number: int
    variable: str
    label: str | None = None
    description: str | None = None
    unit: str | None = None


def _text(value: object) -> str | None:
    """Return a cell value as text, keeping it otherwise unchanged; blanks become None."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    return value if isinstance(value, str) else str(value)


def _check_headers(found: tuple) -> None:
    """Accept the four headers in order (case and surrounding spaces ignored)."""
    while found and _text(found[-1]) is None:  # ignore empty trailing columns
        found = found[:-1]
    names = tuple((_text(cell) or "").strip().lower() for cell in found)
    if names != HEADERS:
        shown = " | ".join(str(cell) if cell is not None else "(empty)" for cell in found)
        raise InputFormatError(
            f"The first row of the sheet must be exactly: {EXPECTED}\n"
            f"  found: {shown or '(nothing)'}\n"
            "  See templates/input_template.xlsx for an example."
        )


def read_source(path: str | Path, sheet: str | None = None) -> list[SourceRow]:
    """Read every non-empty row of ``sheet`` (the first sheet by default)."""
    path = Path(path)
    if not path.is_file():
        raise InputFormatError(f"Input file not found: {path}")
    if path.suffix.lower() != ".xlsx":
        raise InputFormatError(f"The input must be an Excel .xlsx file, not {path.name}")
    workbook = load_workbook(path, read_only=True, data_only=False)
    try:
        if sheet is not None and sheet not in workbook.sheetnames:
            raise InputFormatError(f"Sheet {sheet!r} not found in {path.name}")
        worksheet = workbook[sheet] if sheet is not None else workbook.worksheets[0]
        values = worksheet.iter_rows(values_only=True)
        _check_headers(tuple(next(values, ())))

        rows = []
        for number, record in enumerate(values, start=2):
            variable, label, description, unit = (
                _text(record[i]) if i < len(record) else None for i in range(len(HEADERS)))
            extra = [cell for cell in record[len(HEADERS):] if _text(cell) is not None]
            if extra:
                raise InputFormatError(f"Row {number} has values outside the four columns "
                                       f"({EXPECTED})")
            if not any((variable, label, description, unit)):
                continue
            if variable is None:
                raise InputFormatError(f"Row {number} has no variable name (column A)")
            rows.append(SourceRow(number, variable, label, description, unit))
        if not rows:
            raise InputFormatError(f"No variables found below the header row in {path.name}")
        return rows
    finally:
        workbook.close()
