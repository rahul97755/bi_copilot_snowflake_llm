import re
from typing import Dict

def extract_number(text):
    import re
    m = re.search(r"\d+", text)
    return int(m.group()) if m else None


def finalize_intent(question, intent):
    """
    Final deterministic intent enrichment.
    Ensures filters are applied even with GROUP BY.
    """
    q = question.lower()

    # Always ensure structure
    intent.setdefault("metrics", [])
    intent.setdefault("group_by", [])
    intent.setdefault("filters", {})

    # -------- DPD RANGE ENFORCEMENT --------
    # Matches:
    #  - >= 60 and <= 90 DPD
    #  - between 60 and 90 DPD
    #  - 60 to 90 DPD
    match = re.search(
        r'(?:>=\s*(\d+)\s*and\s*<=\s*(\d+)|between\s*(\d+)\s*and\s*(\d+)|(\d+)\s*to\s*(\d+))',
        q
    )

    if match:
        nums = [int(x) for x in match.groups() if x is not None]
        intent["filters"]["dpd_range"] = {
            "from": min(nums),
            "to": max(nums)
        }

    # -----------------------------
    # TOP / HIGHEST / LOWEST LOGIC
    # -----------------------------
    if "top" in q or "highest" in q or "largest" in q:
        # Default ordering
        if intent.get("metrics"):
            intent["order_by"] = intent["metrics"][0]
            intent["order"] = "DESC"

        # Extract number (top 10, top 5, etc.)
        #import re
        match = re.search(r"top\s+(\d+)", q)
        if match:
            intent["limit"] = int(match.group(1))
        else:
            intent["limit"] = 10  # safe default

    if "lowest" in q or "bottom" in q:
        if intent.get("metrics"):
            intent["order_by"] = intent["metrics"][0]
            intent["order"] = "ASC"

        #import re
        match = re.search(r"(lowest|bottom)\s+(\d+)", q)
        if match:
            intent["limit"] = int(match.group(2))
        else:
            intent["limit"] = 10
        
    # 2. LESS / GREATER THAN
    # -------------------------
    if "less than" in q or "<" in q:
        intent.setdefault("filters", {})
        intent["filters"]["dpd"] = {
            "op": "<",
            "value": extract_number(q)
        }

    if "greater than" in q or "more than" in q:
        intent.setdefault("filters", {})
        intent["filters"]["dpd"] = {
            "op": ">",
            "value": extract_number(q)
        }
    
    # TOP N
    # -------------------------
   
    m = re.search(r"top\s+(\d+)", q)
    if m:
        intent["limit"] = int(m.group(1))

    # -------------------------
    # DISBURSEMENT METRIC
    # -------------------------
    if "disbursement" in q or "loan given" in q:
        if "total_disbursement" not in intent["metrics"]:
            intent["metrics"].append("total_disbursement")

    # -------------------------
    # GROUP BY PRODUCT
    # -------------------------
    if "product" in q:
        if "product" not in intent["group_by"]:
            intent["group_by"].append("product")

    # 



    return intent



def remove_redundant_group_by(intent):
    filters = intent.get("filters", {})
    group_by = intent.get("group_by", [])

    cleaned_group_by = []

    for dim in group_by:
        if dim in filters:
            fval = filters[dim]

            # 🔹 Case 1: categorical equality filter
            if isinstance(fval, dict):
                op = fval.get("op")

                # single-value filter → remove from group_by
                if op in ("=", "=="):
                    continue

            # 🔹 Case 2: simple string filter (fallback)
            if isinstance(fval, str):
                continue

        cleaned_group_by.append(dim)

    intent["group_by"] = cleaned_group_by
    return intent
