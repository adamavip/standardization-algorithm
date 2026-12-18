"""Shared fixtures: a fake language model and a small source workbook."""

import json
from pathlib import Path

import pytest
from openpyxl import Workbook

from semantic_standardization.s03_vocabularies import load_vocabularies
from semantic_standardization.s05_annotation import Annotation

ONTOLOGIES = Path(__file__).resolve().parents[1] / "data" / "ontologies"


def annotation(**overrides) -> dict:
    """A valid annotation dictionary; override any field."""
    values = dict(
        var_en="Country", label_en="Country", st_var_sp="pais", st_var_en="country",
        concept_name_en="country", description="Country of the site.", unit="unknown",
        unit_origin="unknown", method="unknown", scale="nominal", domain="cross-cutting",
        domain_confidence="high", ref_source="ICASA", ref_term="field_country", ref_id="",
        mapping_relation="skos:exactMatch", xref_source="CAROB/terminag", xref_term="country",
        xref_relation="skos:exactMatch", review_notes="",
    )
    values.update(overrides)
    return values


def make_annotation(**overrides) -> Annotation:
    return Annotation.from_dict(annotation(**overrides))


class FakeClient:
    """Answers every item from its variable name and records each call."""

    model = "fake-model"

    def __init__(self, fail_first: int = 0):
        self.calls = []
        self.fail_first = fail_first

    def complete(self, instructions: str, data: str, schema: dict) -> str:
        self.calls.append(json.loads(data))
        if len(self.calls) <= self.fail_first:
            return '{"items": []}'
        items = []
        for item in json.loads(data):
            stem = item["variable"].lower().removesuffix("_c")
            stem = stem.split("_", 1)[1] if stem[:2] in ("h1", "e2") else stem
            heading = item["variable"].endswith("html_c")
            unit = {"kilogramos": "kg"}.get(item["unit"], "unknown")
            items.append({"id": item["id"], **annotation(
                var_en=item["variable"], label_en=item["label"], st_var_sp=stem,
                st_var_en=stem, concept_name_en=stem.rstrip("_0123456789"), unit=unit,
                scale="continuous" if item["unit"] else "nominal",
                domain="form element (non-data)" if heading else "agronomy",
                ref_source="none" if heading else "CAROB/terminag",
                ref_term="" if heading else "plot_id",
                mapping_relation="none" if heading else "skos:closeMatch",
                xref_source="none", xref_term="", xref_relation="none",
            )})
        return json.dumps({"items": items})


@pytest.fixture(scope="session")
def vocabularies():
    return load_vocabularies(ONTOLOGIES)


def make_input(path: Path, rows, headers=("variable", "label", "description", "unit")) -> Path:
    """Save ``rows`` under ``headers`` as an input workbook."""
    book = Workbook()
    book.active.append(headers)
    for row in rows:
        book.active.append(row)
    book.save(path)
    return path


@pytest.fixture
def source_workbook(tmp_path: Path) -> Path:
    """Six form fields (one repeated) with an empty row in between."""
    return make_input(tmp_path / "source.xlsx", [
        ("h1_html_c", "Implementos de aplicación", None, None),
        ("h18_implemento_1_c", "Implemento 1", None, None),
        ("h18_implemento_2_c", "Implemento 2", None, None),
        (None, None, None, None),
        ("Deparatmento_HND_c", "Departamento:", None, None),
        ("Parcela", "=SUM(A1)", "Parcela del productor", None),
        ("h18_implemento_1_c", "Implemento 1", None, None),
    ])


@pytest.fixture
def variables_workbook(tmp_path: Path) -> Path:
    """Variables with descriptions and units, using capitalized headers."""
    return make_input(tmp_path / "variables.xlsx", [
        ("rendimiento", "Rendimiento de grano", "Peso del grano por hectárea", "kilogramos"),
        ("altura_planta", "Altura de la planta", None, "cm"),
        ("variedad", "Variedad sembrada", None, None),
    ], headers=("Variable", "Label", " Description ", "UNIT"))
