import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

from semantic_standardization import s09_pipeline as pipeline
from semantic_standardization.s01_source import read_source
from semantic_standardization.s08_output1 import HEADERS, SHEET_NAME

from .conftest import ONTOLOGIES, FakeClient, make_input

PROJECT = Path(__file__).resolve().parents[1]


def read_output(path):
    sheet = load_workbook(path)[SHEET_NAME]
    assert tuple(c.value for c in sheet[1]) == HEADERS
    return sheet, [dict(zip(HEADERS, r)) for r in sheet.iter_rows(min_row=2, values_only=True)]


def test_make_items_gives_equal_items_for_identical_rows(source_workbook):
    items = pipeline.make_items(read_source(source_workbook))
    assert len(items) == 6 and len(set(items)) == 5 and items[5] == items[1]


def test_run_writes_output1_in_the_output_folder(source_workbook, tmp_path):
    client = FakeClient()
    path = pipeline.run(source_workbook, tmp_path / "results", client,
                        ontologies=ONTOLOGIES, workers=1)
    assert path == tmp_path / "results" / "source_Output1.xlsx"
    assert (tmp_path / "results" / "source_Output1.cache.json").is_file()
    assert sum(len(call) for call in client.calls) == 5  # the repeated row is sent once

    assert load_workbook(path).sheetnames == [SHEET_NAME, "README"]
    sheet, rows = read_output(path)
    assert [r["row_id"] for r in rows] == [
        "VQ-00002", "VQ-00003", "VQ-00004", "VQ-00006", "VQ-00007", "VQ-00008"]
    heading, first, second, department, plot, repeat = rows
    assert heading["status"] == "not mappable (form element)"
    assert (first["form_prefix"], first["repeat_index"]) == ("h18", "1")
    assert first["concept_id"] == second["concept_id"] == repeat["concept_id"]
    assert first["group_check"] == "auto – same label pattern"
    assert first["ref_id"] == "plot_id" and first["status"] == "accepted – ID verified in source"
    assert department["country"] == "Honduras" and first["field_type"] is None
    assert plot["label_sp"] == "=SUM(A1)"
    assert sheet.cell(row=6, column=HEADERS.index("label_sp") + 1).data_type == "s"
    assert sheet.freeze_panes == "B2"

    with pytest.raises(FileExistsError, match="--overwrite"):
        pipeline.run(source_workbook, tmp_path / "results", client, ontologies=ONTOLOGIES)


def test_description_and_unit_reach_the_model_and_the_output(variables_workbook, tmp_path):
    client = FakeClient()
    path = pipeline.run(variables_workbook, tmp_path, client, ontologies=ONTOLOGIES, workers=1)
    _, rows = read_output(path)
    assert [(r["unit"], r["unit_origin"]) for r in rows] == [
        ("kg", "source unit column"), ("cm", "source unit column"), ("unknown", "unknown")]
    sent = client.calls[0][0]
    assert (sent["description"], sent["unit"]) == ("Peso del grano por hectárea", "kilogramos")


def test_main_requires_input_and_output_folder(variables_workbook, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(pipeline, "OpenAIClient", lambda model: FakeClient())
    with pytest.raises(SystemExit):
        pipeline.main([str(variables_workbook)])  # no output folder
    assert pipeline.main([str(variables_workbook), str(tmp_path / "out"), "--workers", "1"]) == 0
    assert (tmp_path / "out" / "variables_Output1.xlsx").is_file()
    assert "Done." in capsys.readouterr().out


def test_main_reports_format_errors_before_contacting_openai(tmp_path, monkeypatch, capsys):
    def no_client(model):
        raise AssertionError("OpenAI must not be contacted for a bad input")

    monkeypatch.setattr(pipeline, "OpenAIClient", no_client)
    bad = make_input(tmp_path / "bad.xlsx", [("a", "b", "c")], headers=("variable", "label", "x"))
    with pytest.raises(SystemExit) as stop:
        pipeline.main([str(bad), str(tmp_path)])
    assert stop.value.code == 1
    assert "variable | label | description | unit" in capsys.readouterr().err


def test_main_py_runs_from_another_folder(tmp_path):
    result = subprocess.run([sys.executable, str(PROJECT / "main.py"), "--help"],
                            cwd=tmp_path, capture_output=True, text=True, check=True)
    assert "output_dir" in result.stdout and "variable | label | description | unit" in result.stdout
