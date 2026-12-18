from semantic_standardization.s07_concepts import (
    LABELS_DIFFER, SAME_LABELS, SINGLE, ConceptInput, assign_concepts,
)


def test_concepts_group_repeats_and_shared_names():
    rows = [
        ConceptInput("h18_implemento_1_c", "Implemento 1", "implemento", "application_implement"),
        ConceptInput("n1_implemento_4_c", "Implemento 4", "implemento", "harvest_implement"),
        ConceptInput("Pais", "País", "pais", "country"),
        ConceptInput("País", "País del sitio", "pais", "country"),
        ConceptInput("Pais", "País", "pais", "country"),
        ConceptInput("area_c", "Área", "area", "area"),
    ]
    concepts = assign_concepts(rows)
    assert concepts[0] == concepts[1]  # same stem and label pattern
    assert concepts[0].name == "application_implement"  # tie broken alphabetically
    assert concepts[0].group_check == SAME_LABELS
    assert concepts[2] == concepts[3] == concepts[4]
    assert concepts[2].group_check == LABELS_DIFFER
    assert concepts[5].group_check == SINGLE
    assert [c.concept_id for c in concepts] == [
        "CPT-0001", "CPT-0001", "CPT-0003", "CPT-0003", "CPT-0003", "CPT-0002"]


def test_rows_without_label_are_grouped_by_name_only():
    concepts = assign_concepts([ConceptInput("a", None, "a", "x"), ConceptInput("b", None, "b", "y")])
    assert concepts[0] != concepts[1]
