from typing import Dict
from app.semantic.semantic_model import SEMANTIC_MODEL


def is_valid_analytics_intent(intent):
    """
    An intent is valid ONLY if it has at least one metric
    """
    if intent is None:
        return False

    metrics = intent.get("metrics", [])
    if not metrics:
        return False

    # Ensure metrics are known
    for m in metrics:
        if m not in SEMANTIC_MODEL["metrics"]:
            return False

    return True
