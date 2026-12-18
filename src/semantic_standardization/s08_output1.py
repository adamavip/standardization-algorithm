"""Step 05 – assemble and write the Output1_Dictionary workbook."""

import os
import tempfile
from collections.abc import Iterable
from pathlib import Path

from openpyxl import Workbook
from openpyxl.cell import Cell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .s01_source import SourceRow
from .s02_naming import NameParts, slug
from .s05_annotation import Annotation
from .s06_mapping import Reference
from .s07_concepts import Concept

SHEET_NAME = "Output1_Dictionary"

# Column order and display width of the reference Output1_Dictionary sheet.
COLUMNS = (
    ("row_id", 11), ("source_row", 9), ("concept_id", 11), ("concept_name_en", 28),
    ("repeat_index", 9), ("form_prefix", 9), ("group_check", 28),
    ("agrology_instance", 20), ("module_sp", 22), ("module_en", 22), ("country", 11),
    ("field_type", 12), ("catalog", 22), ("var_sp", 28), ("label_sp", 40),
    ("var_en", 28), ("label_en", 40), ("st_var_sp", 28), ("st_var_en", 28),
    ("unit", 12), ("unit_origin", 12), ("description", 50), ("method", 18),
    ("scale", 20), ("domain", 16), ("domain_confidence", 11), ("ref_source", 18),
    ("ref_term", 24), ("ref_id", 16), ("ref_version", 40), ("ref_xref", 32),
    ("mapping_relation", 18), ("status", 30), ("review_notes", 60),
)
HEADERS = tuple(name for name, _ in COLUMNS)

# Scales whose values can carry a unit of measurement.
MEASURED_SCALES = ("continuous", "discrete count", "date")

README = (
    ("Output1_Dictionary", "Standardized bilingual variable dictionary: one row per non-empty "
     "source row, in source order."),
    ("01 Preserve source", "var_sp and label_sp are copied unchanged from the input columns "
     "variable and label; row_id (VQ-<row>) and source_row link each row to its input row."),
    ("02 Translate & standardize", "var_en and label_en are machine translations. st_var_sp / "
     "st_var_en drop form prefixes, the _c suffix and country codes, and follow terminag or "
     "ICASA names where one fits."),
    ("03 Classify", "domain (agronomy, socioeconomic, cross-cutting, breeding, form element) "
     "with domain_confidence; unit, method and scale only when the source states them, "
     "otherwise 'unknown'."),
    ("04 Map & validate", "Reference cascade – agronomy: Crop Ontology → AgrO → CAROB/terminag "
     "→ AGROVOC; socioeconomic: SEONT; cross-cutting: ICASA. terminag and ICASA IDs are "
     "verified against pinned local copies; other sources are proposals to verify."),
    ("Concept grouping", "concept_id groups variables that differ only by form prefix, repeat "
     "number or wording; repeat_index and form_prefix are parsed from the variable name."),
    ("Not in source", "field_type, agrology_instance, module_sp, module_en and catalog are not "
     "part of the input format and are left blank; country is read from codes such as _HND. "
     "The input unit column, when filled, sets unit (unit_origin 'source unit column'); the "
     "input description guides the English description."),
    ("Machine-assisted", "Translations, descriptions, domains and proposed terms were produced "
     "by a language model and must be reviewed before publication."),
)


def _unit(source_unit: str | None, annotation: Annotation,
          reference: Reference) -> tuple[str, str]:
    """Return ``(unit, unit_origin)``.

    Priority: the source's unit column (as standardized by the model), then a
    unit stated in the name or label, then the unit of a verified reference
    term. Without a unit column, units apply to measured scales only.
    """
    stated = annotation.unit not in ("", "unknown")
    if source_unit:
        return (annotation.unit if stated else source_unit), "source unit column"
    if annotation.scale not in MEASURED_SCALES:
        return "unknown", "unknown"
    if stated:
        return annotation.unit, "source label"
    if reference.unit:
        return reference.unit, "reference"
    return "unknown", "unknown"


def build_row(source: SourceRow, parts: NameParts, annotation: Annotation,
              reference: Reference, concept: Concept) -> tuple:
    """Combine all step results into one Output 1 row, in column order."""
    unit, unit_origin = _unit(source.unit, annotation, reference)
    notes = " ".join(filter(None, [annotation.review_notes, *reference.notes]))
    values = {
        "row_id": f"VQ-{source.row_number:05d}",
        "source_row": source.row_number,
        "concept_id": concept.concept_id,
        "concept_name_en": concept.name,
        "repeat_index": parts.repeat_index,
        "form_prefix": parts.form_prefix,
        "group_check": concept.group_check,
        "country": parts.country,
        "field_type": None,  # Not part of the input format.
        "var_sp": source.variable,
        "label_sp": source.label,
        "var_en": annotation.var_en,
        "label_en": annotation.label_en or None,
        "st_var_sp": slug(annotation.st_var_sp),
        "st_var_en": slug(annotation.st_var_en),
        "unit": unit,
        "unit_origin": unit_origin,
        "description": annotation.description,
        "method": annotation.method or "unknown",
        "scale": annotation.scale,
        "domain": annotation.domain,
        "domain_confidence": annotation.domain_confidence,
        "ref_source": reference.source,
        "ref_term": reference.term,
        "ref_id": reference.term_id,
        "ref_version": reference.version,
        "ref_xref": reference.xref,
        "mapping_relation": reference.relation,
        "status": reference.status,
        "review_notes": notes or None,
    }
    return tuple(values.get(name) for name in HEADERS)


def _style_sheet(sheet, widths: Iterable[int]) -> None:
    """Apply the reference look: green header, Arial, frozen header and filters."""
    header_font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    header_fill = PatternFill("solid", fgColor="2F5D46")
    body_font = Font(name="Arial", size=10)
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    for cell in sheet[1]:
        cell.font, cell.fill = header_font, header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = sheet.dimensions


def _append_text(sheet, values: Iterable) -> None:
    """Append a row, storing every string as text so nothing runs as a formula."""
    cells = []
    for value in values:
        cell = Cell(sheet, value=value)
        if isinstance(value, str):
            cell.data_type = "s"
        cells.append(cell)
    sheet.append(cells)


def write_workbook(rows: Iterable[tuple], path: str | Path, *, overwrite: bool = False) -> Path:
    """Write the Output1_Dictionary and README sheets to ``path``.

    The file is saved to a temporary name first and then moved into place,
    so a failed run never leaves a partial workbook behind.
    """
    path = Path(path)
    if path.suffix.lower() != ".xlsx":
        raise ValueError("Output must be an .xlsx file")
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} exists; choose another name or pass overwrite")

    book = Workbook()
    sheet = book.active
    sheet.title = SHEET_NAME
    sheet.append(HEADERS)
    for row in rows:
        _append_text(sheet, row)
    _style_sheet(sheet, (width for _, width in COLUMNS))

    readme = book.create_sheet("README")
    readme.append(("Topic", "Description"))
    for entry in README:
        _append_text(readme, entry)
    _style_sheet(readme, (24, 110))
    for row in readme.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".xlsx", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        book.save(temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return path
