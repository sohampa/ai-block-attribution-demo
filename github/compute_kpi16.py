"""
KPI #16 computation from PR comments — same tag logic as kpi-verify script.
"""
from __future__ import annotations

AI_REVIEWED_TAGS = ("#ai-block-reviewed", "#ai-block", "#ai-reviewed")
AI_ERROR_TAGS = ("#ai-error", "#hallucination", "factual-error")


def _has_tag(text: str, tags: tuple[str, ...]) -> bool:
    body = (text or "").lower()
    return any(t in body for t in tags)


def compute_kpi16(comments: list[dict]) -> dict:
    """
    comments: list of {"body": "..."} dicts (from GitHub API or demo mock).
    Returns counts + percentage.
    """
    reviewed = 0
    errors = 0
    for c in comments:
        body = c.get("body") or ""
        if not _has_tag(body, AI_REVIEWED_TAGS):
            continue
        reviewed += 1
        if _has_tag(body, AI_ERROR_TAGS):
            errors += 1

    rate = None
    if reviewed > 0:
        rate = errors / reviewed * 100

    return {
        "reviewed_ai_blocks": reviewed,
        "error_ai_blocks": errors,
        "kpi16_percent": rate,
    }
