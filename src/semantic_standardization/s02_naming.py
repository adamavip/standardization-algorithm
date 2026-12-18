"""Deterministic parsing of form variable names.

e-Agrology field names follow loose conventions, for example
``h18_implemento_5_c``: a form prefix (``h18``), the name itself, an
optional repeat number (``5``), optional country code (``HND``) and the
``_c`` suffix that marks custom fields. These rules recover what can be
read from the name alone, without a language model.
"""

import re
import unicodedata
from dataclasses import dataclass

COUNTRY_CODES = {"HND": "Honduras", "GTM": "Guatemala", "GUA": "Guatemala",
                 "COL": "Colombia", "MEX": "Mexico"}

# A form prefix is a short lowercase code followed by digits: t2_, h18_, rs1_.
_FORM_PREFIX = re.compile(r"^([a-z]{1,3}\d{1,3})_(?=.)")
_CUSTOM_SUFFIX = re.compile(r"_c$", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class NameParts:
    """Structural parts of a variable name.

    Attributes:
        form_prefix: Form or section code such as ``t2``, or ``None``.
        repeat_index: Slot numbers joined with dots (``5``, ``3.1``), or ``None``.
        country: Country spelled out from a code such as ``HND``, or ``None``.
        stem: The remaining name as lowercase ASCII snake_case without numbers;
            variables that differ only by prefix or repeat number share a stem.
    """

    form_prefix: str | None
    repeat_index: str | None
    country: str | None
    stem: str


def slug(text: str | None) -> str:
    """Return ``text`` as lowercase ASCII snake_case (accents removed)."""
    if not text:
        return ""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_text.casefold()).strip("_")


def label_pattern(label: str | None) -> str:
    """Return the label with numbers removed, for comparing repeated fields."""
    return slug(re.sub(r"\d+", " ", label or ""))


def parse_name(variable: str) -> NameParts:
    """Split a variable name into prefix, repeat index, country and stem."""
    name = variable.strip()
    match = _FORM_PREFIX.match(name)
    prefix = match.group(1) if match else None
    rest = _CUSTOM_SUFFIX.sub("", name[match.end():] if match else name)

    tokens = rest.split("_")
    # Country codes are only recognized in upper case, so "col" (cabbage) is kept.
    country = next((COUNTRY_CODES[t] for t in tokens if t in COUNTRY_CODES), None)
    rest = "_".join(t for t in tokens if t not in COUNTRY_CODES)

    numbers = re.findall(r"\d+", rest)
    return NameParts(
        form_prefix=prefix,
        repeat_index=".".join(numbers) or None,
        country=country,
        stem=slug(re.sub(r"\d+", " ", rest)),
    )
