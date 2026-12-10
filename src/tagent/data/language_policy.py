"""Source-language eligibility of a submission (data quality; Andrew's policy).

Applies Andrew's static classifier (``tagent.data.source_language``, copied
unchanged from andrew/prototype01, rules 1.1) and his provisional policy of
2026-11-29 (eligibility.py DEFAULT_POLICY, version 1.0). Only ``eligible``
submissions may become starters, as in his runner's strict default
(DECISIONS.md, "Starter source-language eligibility"). Nothing is run.
"""

from __future__ import annotations

from typing import Any

from tagent.data.source_language import RULES_VERSION, classify_source

POLICY_VERSION = "1.0"
STATUS = {
    "valid_python3": "eligible",
    "python3_syntax_error": "eligible",
    "python3_questionable": "review_required",
    "python_version_ambiguous": "review_required",
    "ambiguous": "review_required",
    "python2": "excluded",
    "non_python": "excluded",
    "mixed_language": "excluded",
    "empty": "excluded",
    "corrupted_or_truncated": "excluded",
}


def language_label(source: str | None) -> dict[str, Any]:
    finding = classify_source(source)
    return {
        "classification": finding.classification,
        "detected_language": finding.detected_language,
        "reason_codes": list(finding.reason_codes),
        "status": STATUS.get(finding.classification, "review_required"),
        "rules_version": RULES_VERSION,
        "policy_version": POLICY_VERSION,
    }


def language_eligible(source: str | None) -> bool:
    return language_label(source)["status"] == "eligible"
