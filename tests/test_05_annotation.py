import json

import pytest

from semantic_standardization.s05_annotation import (
    Annotator, Item, build_instructions, response_schema,
)

from .conftest import FakeClient, annotation


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda seconds: None)


def test_schema_requires_every_annotation_field():
    entry = response_schema()["properties"]["items"]["items"]
    assert entry["required"] == list(entry["properties"]) and len(entry["required"]) == 21
    assert "form element (non-data)" in entry["properties"]["domain"]["enum"]


def test_instructions_list_vocabularies(vocabularies):
    instructions = build_instructions(vocabularies)
    assert "field_country" in instructions and "plot_id" in instructions


def test_item_input_has_the_four_input_fields():
    assert Item("a", "A", None, "kg").as_input("1") == {
        "id": "1", "variable": "a", "label": "A", "description": "", "unit": "kg"}


def test_annotator_caches_and_retries(tmp_path):
    items = [Item("a_c", "A"), Item("b_c", "B"), Item("a_c", "A")]
    client = FakeClient(fail_first=1)
    cache = tmp_path / "cache.json"
    result = Annotator(client, "rules", cache, batch_size=1, workers=1).annotate(items)
    assert len(client.calls) == 3  # one failed attempt, then one call per unique item
    assert result[items[0]].var_en == "a_c" and len(json.loads(cache.read_text())) == 2

    again = FakeClient()
    Annotator(again, "rules", cache).annotate(items)
    assert again.calls == []
    Annotator(again, "other rules", cache).annotate(items[:1])
    assert len(again.calls) == 1  # new instructions invalidate the cache


def test_cache_key_depends_on_every_input_field(tmp_path):
    annotator = Annotator(FakeClient(), "rules", tmp_path / "c.json")
    keys = {annotator.key(item) for item in (
        Item("a"), Item("a", "A"), Item("a", "A", "about a"), Item("a", "A", "about a", "kg"))}
    assert len(keys) == 4


def test_annotator_rejects_invalid_enum(tmp_path):
    class BadClient(FakeClient):
        def complete(self, instructions, data, schema):
            return json.dumps({"items": [{"id": "1", **annotation(domain="weather")}]})

    with pytest.raises(ValueError, match="domain"):
        Annotator(BadClient(), "rules", tmp_path / "c.json", retries=2).annotate(
            [Item("x")])
