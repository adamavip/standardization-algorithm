import pytest

from semantic_standardization import s06_mapping as mapping

from .conftest import make_annotation


def test_verified_local_term_is_accepted_with_vocabulary_id(vocabularies):
    reference = mapping.resolve_reference(make_annotation(ref_id="WRONG"), vocabularies)
    assert (reference.source, reference.term_id, reference.status) == (
        "ICASA", "FL_LOC_1", mapping.ACCEPTED)
    assert reference.xref.startswith("terminag: country (skos:exactMatch)")
    assert "ENVO_00000009" in reference.xref


@pytest.mark.parametrize("overrides, status, term_id", [
    (dict(mapping_relation="skos:broadMatch"), mapping.PROPOSED_VERIFIED, "FL_LOC_1"),
    (dict(ref_term="made_up_name"), mapping.CANDIDATE, None),
    (dict(domain="agronomy", ref_source="AGROVOC", ref_term="maize"), mapping.CANDIDATE, None),
    (dict(domain="agronomy", ref_source="AgrO", ref_term="x", ref_id="AGRO_1"),
     mapping.PROPOSED_TO_VERIFY, "AGRO_1"),
    (dict(ref_source="SEONT", ref_term="income"), mapping.NO_MATCH, None),
    (dict(domain="form element (non-data)"), mapping.NOT_MAPPABLE, None),
    (dict(domain="breeding"), mapping.DEFERRED, None),
])
def test_status_rules(vocabularies, overrides, status, term_id):
    reference = mapping.resolve_reference(make_annotation(**overrides), vocabularies)
    assert (reference.status, reference.term_id) == (status, term_id)
    if status in (mapping.CANDIDATE, mapping.PROPOSED_TO_VERIFY):
        assert reference.version == mapping.KNOWLEDGE_BASED


def test_out_of_cascade_proposal_is_dropped_with_a_note(vocabularies):
    reference = mapping.resolve_reference(
        make_annotation(ref_source="SEONT", ref_term="income"), vocabularies)
    assert reference.source == "none" and "dropped" in reference.notes[0]


def test_out_of_cascade_local_term_becomes_cross_reference(vocabularies):
    reference = mapping.resolve_reference(make_annotation(
        ref_source="CAROB/terminag", ref_term="adm1", mapping_relation="skos:closeMatch",
        xref_source="none", xref_term="", xref_relation="none"), vocabularies)
    assert (reference.source, reference.status) == ("none", mapping.NO_MATCH)
    assert reference.xref.startswith("terminag: adm1 (skos:closeMatch)")
    assert "cross-reference" in reference.notes[0]
