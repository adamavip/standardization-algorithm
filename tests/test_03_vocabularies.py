import pytest

from semantic_standardization.s03_vocabularies import DEFAULT_DIRECTORY, load_icasa

from .conftest import ONTOLOGIES


def test_vocabularies_are_pinned_and_searchable(vocabularies):
    icasa, terminag = vocabularies["ICASA"], vocabularies["CAROB/terminag"]
    assert icasa.find("field_country").term_id == "FL_LOC_1"
    assert icasa.find("fl_loc_1").name == "field_country"
    assert terminag.find("PLOT_ID").term_id == "plot_id"
    assert terminag.find("country").xref == "obo xref (via terminag): ENVO_00000009"
    assert "7b0d817" in icasa.version(icasa.find("TIIMP"))
    assert len(terminag.names()) == len(set(terminag.names()))


def test_default_directory_does_not_depend_on_working_directory():
    assert DEFAULT_DIRECTORY.resolve() == ONTOLOGIES.resolve()


def test_tampered_file_is_rejected(tmp_path):
    source = next(ONTOLOGIES.glob("icasa-*")) / "Management_info.csv"
    (tmp_path / "Management_info.csv").write_bytes(source.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="SHA-256"):
        load_icasa(tmp_path)
