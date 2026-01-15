from typing import Dict
import re


def normalize_intent(intent):
    if isinstance(intent, list):
        return intent[0] if intent else None
    return intent if isinstance(intent, dict) else None


def normalize_filters(filters: dict) -> dict:
    """   Defines a function that takes filters (possibly messy) returns a clean dictionary
         Type hint -> dict means: always returns a dictionary
         "normalize_filters converts ambiguous LLM-generated filters into a strict operator-based structure, 
          enabling deterministic SQL generation."
    """
    normalized = {}

    if not isinstance(filters, dict):
        return normalized

    for fname, fval in filters.items():

        # Already structured correctly
        if isinstance(fval, dict) and "op" in fval:
            normalized[fname] = fval
            continue

        # String like ">90", ">= 60", "< 30"
        if isinstance(fval, str):
            match = re.search(r"(>=|<=|>|<)\s*(\d+)", fval)
            if match:
                normalized[fname] = {
                    "op": match.group(1),
                    "value": int(match.group(2))
                }
                continue

        """Raw number → assume equals  like user may ask " customer with 90 DPD" json "dpd":90 so normalized format 
          "dpd": {
                "op": "=",
                "value": 90
                }"""

        if isinstance(fval, (int, float)):
            normalized[fname] = {
                "op": "=",
                "value": fval
            }

    return normalized

