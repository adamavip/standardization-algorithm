import pytest

from semantic_standardization.s02_naming import label_pattern, parse_name, slug


@pytest.mark.parametrize("variable, prefix, repeat, country, stem", [
    ("t2_Tipo_contratacion_c", "t2", None, None, "tipo_contratacion"),
    ("h18_implemento_5_c", "h18", "5", None, "implemento"),
    ("p13_c3_prod_1_html_c", "p13", "3.1", None, "c_prod_html"),
    ("b1_Etapa_cultivo1_c", "b1", "1", None, "etapa_cultivo"),
    ("rs1_Ciudad_o_poblado_HND_c", "rs1", None, "Honduras", "ciudad_o_poblado"),
    ("ai_empresa_productora_c", None, None, None, "ai_empresa_productora"),
    ("País", None, None, None, "pais"),
    ("lista_asistencia_12_c", None, "12", None, "lista_asistencia"),
])
def test_parse_name(variable, prefix, repeat, country, stem):
    parts = parse_name(variable)
    assert (parts.form_prefix, parts.repeat_index, parts.country, parts.stem) == (
        prefix, repeat, country, stem)


def test_slug_and_label_pattern():
    assert slug("  Número de Plantas (m²) ") == "numero_de_plantas_m2"
    assert slug(None) == ""
    assert label_pattern("Implemento 1") == label_pattern("Implemento 12") == "implemento"
