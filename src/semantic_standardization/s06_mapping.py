"""Step 04 – apply the reference cascade, verify IDs and record a status.

The model proposes a reference term; this module decides what may be
recorded. A proposal outside the domain's cascade is dropped. Terms from the
pinned local vocabularies get their ID from the vocabulary itself, never from
the model; other sources keep the model's proposal, flagged as unverified.
"""

from dataclasses import dataclass

from .s03_vocabularies import ICASA, TERMINAG, Vocabulary
from .s05_annotation import FORM_ELEMENT, Annotation

CASCADE = {
    "agronomy": ("Crop Ontology (CO)", "AgrO", TERMINAG, "AGROVOC", ICASA),
    "socioeconomic": ("SEONT",),
    "cross-cutting": (ICASA,),
    "breeding": (),
    FORM_ELEMENT: (),
}

ACCEPTED = "accepted – ID verified in source"
PROPOSED_VERIFIED = "proposed – ID verified, semantics to review"
PROPOSED_TO_VERIFY = "proposed – ID to verify"
CANDIDATE = "candidate – ID pending"
NO_MATCH = "no suitable match – retain for review"
DEFERRED = "deferred (breeding)"
NOT_MAPPABLE = "not mappable (form element)"

KNOWLEDGE_BASED = "not checked against a release (knowledge-based proposal)"
_EQUIVALENT = ("skos:exactMatch", "skos:closeMatch")


@dataclass(frozen=True, slots=True)
class Reference:
    """Reference columns of one Output 1 row."""

    source: str = "none"
    term: str | None = None
    term_id: str | None = None
    version: str | None = None
    xref: str | None = None
    relation: str = "none"
    status: str = NO_MATCH
    unit: str = ""  # Unit defined by a verified reference term, if any.
    notes: tuple[str, ...] = ()


def _xref(vocabularies: dict[str, Vocabulary], source: str, name: str,
          relation: str) -> list[str]:
    """Return cross-reference text for a term verified in a local vocabulary."""
    vocabulary = vocabularies.get(source)
    term = vocabulary.find(name) if vocabulary else None
    if term is None or relation == "none":
        return []
    label = "terminag" if source == TERMINAG else source
    return [f"{label}: {term.term_id} ({relation})", term.xref]


def resolve_reference(annotation: Annotation,
                      vocabularies: dict[str, Vocabulary]) -> Reference:
    """Turn a model proposal into verified reference columns and a status."""
    domain = annotation.domain
    if domain == FORM_ELEMENT:
        return Reference(status=NOT_MAPPABLE)
    if domain == "breeding":
        return Reference(status=DEFERRED, notes=("Breeding mapping deferred in this version.",))

    source, relation = annotation.ref_source, annotation.mapping_relation
    xref = _xref(vocabularies, annotation.xref_source, annotation.xref_term,
                 annotation.xref_relation)
    notes = []
    if source != "none" and source not in CASCADE[domain]:
        # Outside the cascade a verified term is kept as a cross-reference only.
        demoted = _xref(vocabularies, source, annotation.ref_term, relation)
        notes.append(f"{source} term kept as cross-reference (outside the {domain} cascade)."
                     if demoted else f"{source} proposal dropped: outside the {domain} cascade.")
        xref = demoted + xref
        source = "none"
    if source == "none" or relation == "none" or not annotation.ref_term:
        return Reference(xref="; ".join(filter(None, xref)) or None, notes=tuple(notes))

    vocabulary = vocabularies.get(source)
    if vocabulary is not None:
        term = vocabulary.find(annotation.ref_term)
        if term is not None:
            return Reference(
                source=source, term=term.name, term_id=term.term_id,
                version=vocabulary.version(term),
                xref="; ".join(filter(None, [term.xref, *xref])) or None,
                relation=relation,
                status=ACCEPTED if relation in _EQUIVALENT else PROPOSED_VERIFIED,
                unit=term.unit, notes=tuple(notes),
            )
        notes.append(f"'{annotation.ref_term}' is not in the pinned {source} list.")
        term_id = None
    else:
        term_id = annotation.ref_id or None
    return Reference(
        source=source, term=annotation.ref_term, term_id=term_id, version=KNOWLEDGE_BASED,
        xref="; ".join(filter(None, xref)) or None, relation=relation,
        status=PROPOSED_TO_VERIFY if term_id else CANDIDATE, notes=tuple(notes),
    )
