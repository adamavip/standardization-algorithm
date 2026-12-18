from pathlib import Path

import pytest

from semantic_standardization.s01_source import InputFormatError, SourceRow, read_source

from .conftest import make_input

TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "input_template.xlsx"


def test_reads_rows_and_keeps_row_numbers(source_workbook):
    rows = read_source(source_workbook)
    assert [r.row_number for r in rows] == [2, 3, 4, 6, 7, 8]
    assert rows[0] == SourceRow(2, "h1_html_c", "Implementos de aplicación")
    assert rows[4] == SourceRow(7, "Parcela", "=SUM(A1)", "Parcela del productor")


def test_headers_ignore_case_and_spaces(variables_workbook):
    rows = read_source(variables_workbook)
    assert rows[0] == SourceRow(2, "rendimiento", "Rendimiento de grano",
                                "Peso del grano por hectárea", "kilogramos")
    assert rows[2].unit is None and rows[2].description is None


def test_template_is_valid_input():
    rows = read_source(TEMPLATE)
    assert rows[0].variable == "rendimiento_grano" and rows[0].unit == "kg/ha"


@pytest.mark.parametrize("headers", [
    ("Variable (field name)", "FIELD TYPE", "LABEL"),  # old layout
    ("variable", "description", "label", "unit"),       # wrong order
    ("variable", "label", "description"),               # missing unit
    ("variable", "label", "description", "unit", "notes"),  # extra column
])
def test_wrong_headers_are_rejected_with_the_expected_format(tmp_path, headers):
    path = make_input(tmp_path / "bad.xlsx", [("a",)], headers=headers)
    with pytest.raises(InputFormatError, match="variable \\| label \\| description \\| unit"):
        read_source(path)


@pytest.mark.parametrize("rows, message", [
    ([(None, "Orphan label", None, None)], "Row 2 has no variable"),
    ([("a", None, None, None, "stray")], "outside the four columns"),
    ([], "No variables"),
])
def test_bad_rows_are_rejected(tmp_path, rows, message):
    with pytest.raises(InputFormatError, match=message):
        read_source(make_input(tmp_path / "bad.xlsx", rows))


def test_missing_file_sheet_and_wrong_type(tmp_path, variables_workbook):
    with pytest.raises(InputFormatError, match="not found"):
        read_source(tmp_path / "missing.xlsx")
    with pytest.raises(InputFormatError, match="Sheet 'Other' not found"):
        read_source(variables_workbook, sheet="Other")
    (tmp_path / "list.csv").write_text("variable,label,description,unit\n")
    with pytest.raises(InputFormatError, match=".xlsx"):
        read_source(tmp_path / "list.csv")
