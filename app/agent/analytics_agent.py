
from app.intent.extractor import extract_intent
from app.intent.normalizer import normalize_intent
from app.intent.finalizer import finalize_intent
from app.intent.finalizer import remove_redundant_group_by
from app.intent.validator import is_valid_analytics_intent # type: ignore
import json

def needs_clarification(question, intent):
    """
    Detect ambiguous analytics questions
    """
    q = question.lower()
    metrics = intent.get("metrics", [])
    group_by = intent.get("group_by", [])

    # Example: "average customer by city"
    if "avg" in " ".join(metrics) and "customer" in q:
        return (
            "Your question is ambiguous. "
            "Do you want:\n"
            "1️⃣ Average DPD by city, or\n"
            "2️⃣ Average outstanding amount by city?"
        )

    return None


def analytics_agent(question, mcp_client):
    # 1️⃣ Extract intent using LLM
    intent = extract_intent(question)
    intent = normalize_intent(intent)

    if intent is None:
        return "This question is outside the analytics scope."

    # 2️⃣ Finalize intent (rule-based enforcement)
    intent = finalize_intent(question, intent)

    # 🔹 ADD INTENT SUPPORT (NEW KEYS)
    intent.setdefault("metrics", [])
    intent.setdefault("group_by", [])
    intent.setdefault("filters", {})
    intent.setdefault("order_by", None)
    intent.setdefault("order", "DESC")
    intent.setdefault("limit", None)
    intent.setdefault("having", {})

    # 🔥 3️⃣ REMOVE REDUNDANT GROUP BY (THIS IS THE FIX)
    intent = remove_redundant_group_by(intent)

    # 4️⃣ Validate analytics intent
    if not is_valid_analytics_intent(intent):
        return "This question is outside the analytics scope."

    # 5️⃣ Clarification check
    clarification = needs_clarification(question, intent)
    if clarification:
        return clarification

    # 6️⃣ Debug
    print("🧠 FINAL INTENT:")
    print(json.dumps(intent, indent=2))

    # 7️⃣ Execute via MCP
    rows = mcp_client.call(intent)
    return rows if rows else "No data found."
