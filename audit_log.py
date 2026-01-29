import csv
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List


AUDIT_LOG_PATH = "audit_log.csv"


@dataclass
class DecisionResult:
    recommended_action: str
    confidence: float
    reasons: List[str]


def ai_confidence_stub(text: str) -> float:
    """
    Stubbed confidence estimator (placeholder for a real model).
    Higher confidence if text appears routine; lower if sensitive keywords appear.
    """
    t = (text or "").lower()
    sensitive = ["bank", "routing", "wire", "account", "password", "social security", "ssn"]
    if any(k in t for k in sensitive):
        return 0.55
    return 0.85


def decide(item: Dict) -> DecisionResult:
    """
    Transparent decision logic: easy to audit and explain.
    """
    reasons: List[str] = []
    amount = float(item.get("amount", 0) or 0)
    category = (item.get("category") or "").strip().lower()
    description = item.get("description") or ""

    confidence = ai_confidence_stub(description)

    # Category-based controls
    if category in {"bank_change", "security"}:
        reasons.append("Sensitive category requires strict control")
        recommended = "REJECT"
        confidence = min(confidence, 0.60)

    # Amount-based controls
    elif amount >= 5000:
        reasons.append("High amount (>= $5,000) requires escalation")
        recommended = "NEEDS_REVIEW"
        confidence = min(confidence, 0.75)

    elif amount >= 1000:
        reasons.append("Moderate amount (>= $1,000) requires review")
        recommended = "NEEDS_REVIEW"

    else:
        reasons.append("Low risk profile based on amount and category")
        recommended = "APPROVE"

    # Attach the stubbed AI signal (explicitly labeled)
    reasons.append(f"AI confidence stub = {confidence:.2f}")
    return DecisionResult(recommended_action=recommended, confidence=confidence, reasons=reasons)


def ensure_audit_header(path: str) -> None:
    """
    Creates the audit log with a header if it doesn't exist.
    """
    try:
        with open(path, "r", encoding="utf-8") as _:
            return
    except FileNotFoundError:
        pass

    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "timestamp_utc",
            "request_id",
            "category",
            "amount",
            "system_recommendation",
            "confidence",
            "human_action",
            "human_notes",
            "reasons"
        ])


def human_override_gate(req_id: str, system_reco: str) -> (str, str):
    """
    Human-in-the-loop: allow a human to accept system recommendation or override.
    """
    print(f"\nHUMAN OVERRIDE (optional) for {req_id}")
    print(f"System recommendation: {system_reco}")
    print("Enter action: APPROVE / REJECT / KEEP (accept system recommendation)")

    while True:
        action = input("> ").strip().upper()
        if action in {"APPROVE", "REJECT", "KEEP"}:
            break
        print("Please type APPROVE, REJECT, or KEEP.")

    notes = ""
    if action != "KEEP":
        print("Optional notes (press Enter to skip):")
        notes = input("> ").strip()

    return action, notes


def main():
    with open("sample_inputs.json", "r", encoding="utf-8") as f:
        items = json.load(f)

    ensure_audit_header(AUDIT_LOG_PATH)

    for item in items:
        req_id = item.get("id", "UNKNOWN")
        result = decide(item)

        print("\n--------------------------------------")
        print(f"Request: {req_id}")
        print(f"Category: {item.get('category')}")
        print(f"Amount: ${item.get('amount')}")
        print(f"Description: {item.get('description')}")
        print(f"\nSystem recommendation: {result.recommended_action}")
        print(f"Confidence: {result.confidence:.2f}")
        print("Reasons:")
        for r in result.reasons:
            print(f"- {r}")

        human_action, human_notes = human_override_gate(req_id, result.recommended_action)
        final_action = result.recommended_action if human_action == "KEEP" else human_action

        ts = datetime.now(timezone.utc).isoformat()
        with open(AUDIT_LOG_PATH, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                ts,
                req_id,
                item.get("category"),
                item.get("amount"),
                result.recommended_action,
                f"{result.confidence:.2f}",
                final_action,
                human_notes,
                " | ".join(result.reasons),
            ])

        print(f"Final action recorded: {final_action}")

    print(f"\nAudit log written to: {AUDIT_LOG_PATH}")


if __name__ == "__main__":
    main()
