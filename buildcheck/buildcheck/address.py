"""Address normalisation and the supported-municipality gate."""
from __future__ import annotations

import re
from dataclasses import dataclass

# MassGIS TOWN_ID values verified against the parcel layer on 2026-12-05.
SUPPORTED = {
    "NEWTON": {"town_id": 207, "zoning_adapter": "newton"},
    "CAMBRIDGE": {"town_id": 49, "zoning_adapter": "cambridge"},
}
EXCLUDED = {
    "BOSTON": "Boston is excluded: it zones under its own enabling act (not M.G.L. c.40A), "
              "and its ADU regime has not been separately reviewed.",
}

# Postal village names that lie wholly inside Newton. The parcel's TOWN_ID is still checked.
ALIASES = {v: "NEWTON" for v in (
    "NEWTON CENTRE", "NEWTON CENTER", "WEST NEWTON", "NEWTONVILLE", "NEWTON HIGHLANDS",
    "NEWTON UPPER FALLS", "NEWTON LOWER FALLS", "AUBURNDALE", "WABAN", "NONANTUM")}
AMBIGUOUS_PLACES = {
    "CHESTNUT HILL": "Chestnut Hill spans Newton, Brookline and Boston; enter the municipality "
                     "(e.g. Newton) rather than the postal village.",
}

SUFFIXES = {
    "STREET": "ST", "STR": "ST", "AVENUE": "AVE", "AV": "AVE", "ROAD": "RD", "DRIVE": "DR",
    "LANE": "LN", "PLACE": "PL", "COURT": "CT", "TERRACE": "TER", "TERR": "TER",
    "CIRCLE": "CIR", "BOULEVARD": "BLVD", "PARKWAY": "PKWY", "HIGHWAY": "HWY", "SQUARE": "SQ",
    "PARK": "PARK", "WAY": "WAY", "ROW": "ROW", "PATH": "PATH", "HILL": "HL",
}
DIRECTIONS = {"NORTH": "N", "SOUTH": "S", "EAST": "E", "WEST": "W"}
UNIT_RE = re.compile(r"\s*(?:#|\bUNIT\b|\bAPT\b|\bAPARTMENT\b|\bSUITE\b|\bSTE\b)\s*([A-Z0-9-]+)\s*$")
NUM_RE = re.compile(r"^(\d+[A-Z]?(?:-\d+[A-Z]?)?)\s+(.+)$")


class AddressError(ValueError):
    pass


@dataclass(frozen=True)
class ParsedAddress:
    raw: str
    number: str
    street: str
    unit: str | None

    @property
    def line(self) -> str:
        return f"{self.number} {self.street}"


def normalize_street(s: str) -> str:
    words = re.sub(r"[.,]", " ", s.upper()).split()
    out = []
    for i, w in enumerate(words):
        last = i == len(words) - 1
        if last and w in SUFFIXES:
            out.append(SUFFIXES[w])
        elif w in DIRECTIONS and (i == 0 or last):
            out.append(DIRECTIONS[w])
        else:
            out.append(w)
    return " ".join(out)


def parse_address(raw: str) -> ParsedAddress:
    if not raw or not raw.strip():
        raise AddressError("address is empty")
    s = re.sub(r"\s+", " ", raw.upper().replace(",", " ")).strip()
    unit = None
    m = UNIT_RE.search(s)
    if m:
        unit = m.group(1)
        s = s[: m.start()].strip()
    m = NUM_RE.match(s)
    if not m:
        raise AddressError(f"address must start with a house number: {raw!r}")
    return ParsedAddress(raw=raw, number=m.group(1), street=normalize_street(m.group(2)), unit=unit)


ASSESSOR_VILLAGE_RE = re.compile(r"\s{2,}([A-Z]{2,4})$")


def split_assessor_street(street: str) -> tuple[str, str | None]:
    """Newton's assessor appends a village code after two spaces ('LAKE AVE  AUB')."""
    m = ASSESSOR_VILLAGE_RE.search(street.upper().rstrip())
    if m:
        return street.upper().rstrip()[: m.start()], m.group(1)
    return street, None


def address_matches(parsed: ParsedAddress, number: str | None, street: str | None) -> bool:
    """Exact house number + normalised street, or number inside a hyphenated range (e.g. 12-14).

    Only used *after* the address point has placed us on the parcel, so a stripped village
    code cannot pull in a same-named street elsewhere in town.
    """
    if not number or not street:
        return False
    if normalize_street(split_assessor_street(street)[0]) != parsed.street:
        return False
    number = number.strip().upper()
    if number == parsed.number:
        return True
    rng = re.fullmatch(r"(\d+)-(\d+)", number)
    if rng and parsed.number.isdigit():
        lo, hi = int(rng.group(1)), int(rng.group(2))
        return lo <= int(parsed.number) <= hi and (int(parsed.number) - lo) % 2 == 0
    return False


def municipality_gate(name: str) -> tuple[str, dict]:
    """Return (canonical name, config) or raise AddressError for unsupported towns."""
    key = re.sub(r"\s+", " ", (name or "").strip().upper())
    key = ALIASES.get(key, key)
    if key in AMBIGUOUS_PLACES:
        raise AddressError(AMBIGUOUS_PLACES[key])
    if key in EXCLUDED:
        raise AddressError(EXCLUDED[key])
    if key not in SUPPORTED:
        raise AddressError(f"municipality {name!r} is not supported yet "
                           f"(supported: {', '.join(s.title() for s in SUPPORTED)})")
    return key, SUPPORTED[key]
