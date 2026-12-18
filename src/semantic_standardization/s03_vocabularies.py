"""Pinned local reference vocabularies used to verify ontology IDs.

Two public vocabularies are stored under ``data/ontologies``, each pinned to
a commit and checked against a SHA-256 digest on every load:

* CAROB/terminag – ``controvoc/terminag`` ``variables/*.csv``; the ID is the
  variable name.
* ICASA – ``DSSAT/ICASA-Dictionary`` ``CSV/Management_info.csv``; the ID is
  the ``Code_Display`` column and the term is ``Variable_Name``.

Other sources in the reference cascade (Crop Ontology, AgrO, AGROVOC, SEONT)
are not available offline, so their terms cannot be verified here.
"""

import csv
import hashlib
from dataclasses import dataclass, field
from pathlib import Path

# src/semantic_standardization/ -> project root, so paths work from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DIRECTORY = PROJECT_ROOT / "data" / "ontologies"

TERMINAG = "CAROB/terminag"
ICASA = "ICASA"

TERMINAG_COMMIT = "4e32b852d4a097b39b91b6a234edec8565aab2c1"
TERMINAG_FILES = {f"variables_{name}.csv": digest for name, digest in (
    ("crop", "94a72cfd0219cc46351fbce41a596013adf6bd9d47171ce5c859452a227ca00e"),
    ("management", "d65108356231a4650dbc6f6ece1c9f648628ea3d8e64963cca99825d848acfb8"),
    ("soil", "8190a9268283359dd6ef782de3a3e19f3a927ffa75adb98084c4704262756b37"),
    ("survey", "112699608abf4700714a30893e8899d1f1c87282cb3120fc64e9e509c10a14e7"),
    ("location", "4e58374f8e4569c8938361cf8f78eab6f2e776858c6fc7f59af64a7055ab739e"),
    ("economic", "40548503e66851a35c9d38f8198c8a56dc1d651280816407b5f67c894c2e9e3b"),
    ("general", "4995e03f766951177e8c28873ba6591b96864b3dbc6d2f83a54acc858b6d5179"),
    ("datacollection", "82623704371faa329b1a551062843e4e2376f8b990d3b96cbb8518b2a2f9d3fb"),
    ("metadata", "7fb6fc842595313dacc006aec79c34181bda8091740dc1f353bf8cea1f9cd345"),
    ("carob-metadata", "10a820accf36a9aef204362420dc9bfed49a213468ab9a6d36134d95b449721f"),
    ("crop_chemistry", "2bd253e937a043f8afd552145acdf03995b9610d89fdaab0a15c025ef5564758"),
    ("crop_quality", "65d7b54aeac97792e52679a95c5193b3dc1659c242f8dc77d4493badda2ad1ba"),
    ("genotype", "93f9a3892b7117d8683cdf6bd4cd28d8bb9783305122bcfcac8a790537530192"),
    ("water", "03f17a62ff7101b69144db52830ad7d045a134755d8ac80d6c08fef7fb7ff360"),
    ("weather", "3c455eda561064eceaa30476bd07123826ae465537eae94b16d3be004151d892"),
    ("soillife", "7321b933752b6c84d5c9a91de09c09f4ab50757c58fe26230b2b2bb4adc512c4"),
    ("livestock", "b4584adf9a912dfc5defa28a2199ace64c7745f119a4318975d1757035ffcba6"),
    ("emission", "9e6de5a1d3b31011f4e5aa7b371d6e171b54826785b1905b8fe7949d72d2d134"),
    ("diet", "1d44c38655e8e50555258297060b9ec1747acb55248fc096d96a6eabc54aa113"),
)}
ICASA_COMMIT = "7b0d81745b2ab93c54263f0b4a80fd8d8f95ac76"
ICASA_FILES = {
    "Management_info.csv": "74fcc5427b50c54d54bec94c403b6e4b295697484e7003ef61745635620b4497",
}
RETRIEVED = "2026-12-18"

# ICASA "Unit_or_type" values that describe a data type rather than a unit.
_ICASA_TYPES = {"", "text", "code", "number", "date"}


@dataclass(frozen=True, slots=True)
class Term:
    """One reference variable."""

    term_id: str
    name: str
    description: str = ""
    unit: str = ""
    xref: str = ""  # Cross-reference to another ontology, e.g. an OBO ID.
    file: str = ""


@dataclass
class Vocabulary:
    """A named set of terms that can be looked up by name or ID."""

    source: str
    commit: str
    terms: list[Term] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._index: dict[str, Term] = {}
        for term in self.terms:
            # Earlier entries win; ICASA repeats a few names in other subsets.
            self._index.setdefault(term.name.casefold(), term)
            self._index.setdefault(term.term_id.casefold(), term)

    def find(self, name_or_id: str | None) -> Term | None:
        """Return the term whose name or ID matches (case-insensitive)."""
        return self._index.get((name_or_id or "").strip().casefold())

    def names(self) -> list[str]:
        """Return the unique term names in file order."""
        return list(dict.fromkeys(term.name for term in self.terms))

    def version(self, term: Term) -> str:
        """Describe the pinned release a term was verified against."""
        repository = "controvoc/terminag" if self.source == TERMINAG else "DSSAT/ICASA-Dictionary"
        return f"{self.source} – {repository}@{self.commit[:7]}, {term.file}, retrieved {RETRIEVED}"


def _read_pinned(path: Path, digest: str) -> list[dict[str, str]]:
    """Read a CSV file after checking its SHA-256 digest."""
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 digest for {path}")
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def load_terminag(directory: Path) -> Vocabulary:
    terms = []
    for filename, digest in TERMINAG_FILES.items():
        for record in _read_pinned(directory / filename, digest):
            name = record["name"].strip()
            obo = record.get("obo", "").strip()
            terms.append(Term(
                term_id=name, name=name, description=record["description"].strip(),
                unit=record["unit"].strip(), file=f"variables/{filename}",
                xref=f"obo xref (via terminag): {obo}" if obo else "",
            ))
    return Vocabulary(TERMINAG, TERMINAG_COMMIT, terms)


def load_icasa(directory: Path) -> Vocabulary:
    terms = []
    for filename, digest in ICASA_FILES.items():
        for record in _read_pinned(directory / filename, digest):
            unit = record["Unit_or_type"].strip()
            terms.append(Term(
                term_id=record["Code_Display"].strip(), name=record["Variable_Name"].strip(),
                description=record["Description"].strip(),
                unit="" if unit.casefold() in _ICASA_TYPES else unit, file=f"CSV/{filename}",
            ))
    return Vocabulary(ICASA, ICASA_COMMIT, terms)


def load_vocabularies(root: str | Path = DEFAULT_DIRECTORY) -> dict[str, Vocabulary]:
    """Load both pinned vocabularies, keyed by their ``ref_source`` label."""
    root = Path(root)
    return {
        TERMINAG: load_terminag(root / f"terminag-{TERMINAG_COMMIT}"),
        ICASA: load_icasa(root / f"icasa-{ICASA_COMMIT}"),
    }
