"""Map stored trade codes and survey classes onto shared keys.

OEC rows in the live graph store WCO HS6 in dimensions.wco_hs6_code.
Some stored HS4 strings carry extra leading digits. Last four digits are the heading.
SMI rows already carry BSIC4. taxonomy_crosswalk_links maps BSIC2 13 and 14
to ISIC numeric 13 and 14 (same digits) and to the RMG sector slug.
"""

from __future__ import annotations

import re
from typing import Any


WCO_HS6_RE = re.compile(r"^\d{6}$")


def wco_hs6(raw: str | None) -> str | None:
    """Return a 6-digit WCO HS6 code, or None if the string cannot be read."""
    if raw is None:
        return None
    digits = re.sub(r"\D", "", str(raw))
    if len(digits) == 6:
        return digits
    if len(digits) > 6:
        return digits[-6:]
    return None


def hs4_from_hs6(code: str | None) -> str | None:
    hs6 = wco_hs6(code)
    if hs6 is None:
        return None
    return hs6[:4]


def hs4_from_stored(raw: str | None) -> str | None:
    """Last four digits of a stored HS4 or composite OEC id."""
    if raw is None:
        return None
    digits = re.sub(r"\D", "", str(raw))
    if len(digits) >= 4:
        return digits[-4:]
    return None


def bsic_to_isic_numeric(from_code: str, crosswalk_row: dict[str, Any]) -> str | None:
    """Read bbs_isic_numeric from a taxonomy_crosswalk_links row.

    Live BSIC2 13 and 14 store ISIC numeric 13 and 14. That is not a
    letter-code ISIC Rev 5 class. Callers must keep the numeric grain.
    """
    if not crosswalk_row:
        return None
    if str(crosswalk_row.get("from_code")) != str(from_code):
        return None
    value = crosswalk_row.get("bbs_isic_numeric")
    if value is None or value == "":
        return None
    return str(value)
