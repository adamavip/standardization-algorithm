import pytest

from semantic_standardization.s06_mapping import Reference
from semantic_standardization.s08_output1 import HEADERS, _unit, write_workbook

from .conftest import make_annotation


@pytest.mark.parametrize("source_unit, overrides, reference_unit, expected", [
    (None, dict(scale="binary", unit="kg/ha"), "", ("unknown", "unknown")),
    (None, dict(scale="continuous", unit="%"), "kg", ("%", "source label")),
    (None, dict(scale="continuous"), "kg", ("kg", "reference")),
    ("kilogramos", dict(scale="continuous", unit="kg"), "", ("kg", "source unit column")),
    ("bultos", dict(scale="nominal"), "", ("bultos", "source unit column")),
])
def test_unit_priority(source_unit, overrides, reference_unit, expected):
    assert _unit(source_unit, make_annotation(**overrides), Reference(unit=reference_unit)) == expected


def test_write_workbook_guards(tmp_path):
    row = tuple(range(len(HEADERS)))
    path = write_workbook([row], tmp_path / "out.xlsx")
    with pytest.raises(FileExistsError):
        write_workbook([row], path)
    write_workbook([row], path, overwrite=True)
    with pytest.raises(ValueError, match=".xlsx"):
        write_workbook([row], tmp_path / "out.csv")
