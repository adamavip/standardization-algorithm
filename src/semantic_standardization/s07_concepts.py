"""Concept grouping – link variables that measure the same thing.

Rows are never merged or dropped: every source variable keeps its own row and
receives a ``concept_id``. Two rows belong to the same concept when either

* the model gave them the same ``concept_name_en``, or
* their names share a stem once prefixes and repeat numbers are removed and
  their labels are equal once numbers are removed (``implemento_1`` …
  ``implemento_6`` labelled "Implemento 1" … "Implemento 6").

Concept IDs (``CPT-0001`` …) follow the alphabetical order of concept names.
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from .s02_naming import label_pattern, slug

SINGLE = "single variable"
SAME_LABELS = "auto – same label pattern"
LABELS_DIFFER = "auto – same concept name, labels differ (review grouping)"


@dataclass(frozen=True, slots=True)
class ConceptInput:
    variable: str
    label: str | None
    stem: str
    concept_name: str


@dataclass(frozen=True, slots=True)
class Concept:
    concept_id: str
    name: str
    group_check: str


class _UnionFind:
    def __init__(self, size: int):
        self.parent = list(range(size))

    def find(self, i: int) -> int:
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, a: int, b: int) -> None:
        self.parent[self.find(a)] = self.find(b)


def assign_concepts(rows: Sequence[ConceptInput]) -> list[Concept]:
    """Return the concept of each row, in input order."""
    groups = _UnionFind(len(rows))
    first_seen: dict[tuple, int] = {}
    for index, row in enumerate(rows):
        keys = [("name", slug(row.concept_name) or slug(row.variable))]
        if row.stem and label_pattern(row.label):
            keys.append(("pattern", row.stem, label_pattern(row.label)))
        for key in keys:
            groups.union(index, first_seen.setdefault(key, index))

    members: dict[int, list[int]] = {}
    for index in range(len(rows)):
        members.setdefault(groups.find(index), []).append(index)

    named = {}
    for root, indices in members.items():
        counts = Counter(slug(rows[i].concept_name) or slug(rows[i].variable) for i in indices)
        # Most frequent name wins; ties go to the alphabetically first name.
        named[root] = min(counts, key=lambda name: (-counts[name], name))

    ids = {root: f"CPT-{n:04d}"
           for n, root in enumerate(sorted(named, key=named.get), start=1)}
    checks = {}
    for root, indices in members.items():
        if len({rows[i].variable for i in indices}) == 1:
            checks[root] = SINGLE
        elif len({label_pattern(rows[i].label) for i in indices}) == 1:
            checks[root] = SAME_LABELS
        else:
            checks[root] = LABELS_DIFFER

    return [Concept(ids[root], named[root], checks[root])
            for root in (groups.find(i) for i in range(len(rows)))]
