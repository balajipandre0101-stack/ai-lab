"""Complaint category and department recommendation.

This is a keyword-based demonstration classifier, not a real AI model.
All recommendations require human review.
"""

import re

SIMULATION_LABEL = "Simulated AI Recommendation – Demonstration"

DEFAULT_DEPARTMENT = {
    "Hardware": "IT Hardware Support",
    "Software": "Application Support",
    "Network": "Network Operations",
    "Access": "Identity & Access Management",
    "Other": "Customer Care",
}

TERMS = {
    "Hardware": {
        "strong": (
            r"\b(laptops?|printers?|keyboards?|mouse|monitors?|scanners?|"
            r"chargers?|batter(?:y|ies)|hardware|headsets?|hard ?drives?|"
            r"docking stations?|touchscreens?|cables?)\b"
        ),
        "weak": (
            r"\b(devices?|screens?|overheat(?:s|ing)?|broken|cracked|"
            r"power button)\b"
        ),
    },
    "Software": {
        "strong": (
            r"\b(software|applications?|bugs?|crash(?:es|ed|ing)?|"
            r"install(?:s|ed|ing|ation)?|reinstall(?:ed|ing)?|exports?|"
            r"dashboards?|spinner|freez(?:es|ing)|error messages?)\b"
        ),
        "weak": (
            r"\b(apps?|updates?|errors?|reports?|files?|features?|"
            r"themes?|loads?|loading)\b"
        ),
    },
    "Network": {
        "strong": (
            r"\b(network|wi-?fi|internet|vpn|routers?|bandwidth|latency|"
            r"outages?|disconnect(?:s|ed|ing)?|no connection|connectivity)\b"
        ),
        "weak": r"\b(connection|offline|slow|timeouts?|timed out)\b",
    },
    "Access": {
        "strong": (
            r"\b(passwords?|log(?:s|ged|ging)? (?:me )?(?:in|out)|"
            r"sign(?:s|ed|ing)? (?:me )?(?:in|out)|login|locked out|"
            r"permissions?|access denied|authenticat(?:e|ion)|otp|"
            r"two-factor|verification code)\b"
        ),
        "weak": (r"\b(access|accounts? (?:is |was )?locked|credentials|username)\b"),
    },
}

BILLING = r"\b(charged?|charges|refunds?|invoices?|payments?|billing|subscription)\b"


def matches(text: str, pattern: str) -> list[str]:
    found = re.findall(pattern, text, flags=re.IGNORECASE)
    return list(dict.fromkeys(match.lower() for match in found))


def quote_terms(terms: list[str]) -> str:
    return ", ".join(f'"{term}"' for term in terms[:3])


def classify_category(description: str) -> dict:
    """Return a category and department suggestion or a manual-review outcome."""
    text = description.strip()
    words = text.split()

    if len(words) < 5:
        return {
            "outcome": "unclear",
            "reason": "The description is too short to tell what the problem is.",
        }

    scored = []

    for category, patterns in TERMS.items():
        strong = matches(text, patterns["strong"])
        weak = matches(text, patterns["weak"])
        scored.append(
            {
                "category": category,
                "score": len(strong) * 2 + len(weak),
                "terms": strong + weak,
            }
        )

    scored.sort(key=lambda item: item["score"], reverse=True)
    top = scored[0]
    second = scored[1]

    if top["score"] < 2:
        billing = matches(text, BILLING)

        if billing:
            return {
                "outcome": "suggested",
                "category": "Other",
                "department": "Billing & Accounts",
                "reason": (
                    "No hardware, software, network or access terms found. "
                    f"Mentions {quote_terms(billing)}, "
                    "so billing staff are the best fit."
                ),
            }

        return {
            "outcome": "suggested",
            "category": "Other",
            "department": DEFAULT_DEPARTMENT["Other"],
            "reason": (
                "No hardware, software, network or access terms found, "
                "so it is routed as a general request."
            ),
        }

    if second["score"] == top["score"]:
        return {
            "outcome": "unclear",
            "reason": (
                f"The description points equally to {top['category']} "
                f"({quote_terms(top['terms'])}) and {second['category']} "
                f"({quote_terms(second['terms'])})."
            ),
        }

    return {
        "outcome": "suggested",
        "category": top["category"],
        "department": DEFAULT_DEPARTMENT[top["category"]],
        "reason": (
            f"Mentions {quote_terms(top['terms'])}, "
            f"which suggests the {top['category']} category."
        ),
    }


def create_complaint_recommendation(description: str) -> dict:
    """Combine category recommendation with the existing priority model."""
    from .priority_classifier import predict_priority

    category_result = classify_category(description)

    try:
        priority_result = predict_priority(description)
    except Exception:
        priority_result = {
            "priority": None,
            "confidence": None,
            "status": "unavailable",
        }

    review_state = (
        "Awaiting review"
        if category_result["outcome"] == "suggested"
        else "Manual review"
    )

    return {
        "simulation_label": SIMULATION_LABEL,
        "category_recommendation": category_result,
        "priority_recommendation": priority_result,
        "review_state": review_state,
        "human_approval_required": True,
        "automatically_assigned": False,
    }
