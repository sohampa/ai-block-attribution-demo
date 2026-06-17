#!/usr/bin/env python3
"""
Local end-to-end demo — no GitHub token required.

Simulates:
  1. Developer accepts 3 AI functions → IDE hook writes blocks.jsonl
  2. PR opens → bot posts #ai-block-reviewed comments
  3. Reviewer flags ONE block with #ai-error
  4. KPI #16 is computed
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from attribution.capture import record_ai_block
from attribution.store import reset_ledger
from github.compute_kpi16 import compute_kpi16
from github.post_blocks import build_pr_comments

SAMPLE_FILE = "sample-app/orders_service.py"


def main() -> None:
    print("=" * 72)
    print("KPI #16 Option 1 Demo — AI block attribution (no manual reviewer tagging)")
    print("=" * 72)

    # --- Step 1: IDE hook captures AI accepts (developer machine) ---
    print("\n[1] Developer accepts AI suggestions (IDE hook -> blocks.jsonl)")
    reset_ledger()

    blocks = [
        record_ai_block(
            file_path=SAMPLE_FILE,
            function_name="validate_input",
            start_line=5,
            end_line=7,
            source_tool="github-copilot",
        ),
        record_ai_block(
            file_path=SAMPLE_FILE,
            function_name="fetch_orders",
            start_line=10,
            end_line=13,
            source_tool="github-copilot",
        ),
        record_ai_block(
            file_path=SAMPLE_FILE,
            function_name="calculate_tax",
            start_line=16,
            end_line=18,
            source_tool="github-copilot",
        ),
    ]
    for b in blocks:
        print(f"    captured {b.block_id}  {b.function_name}  lines {b.start_line}-{b.end_line}")

    # --- Step 2: PR opened — GitHub Action posts bot comments ---
    print("\n[2] PR opened — bot auto-posts #ai-block-reviewed comments")
    bot_comments = build_pr_comments([SAMPLE_FILE])
    for c in bot_comments:
        print(f"    PR comment on {c['path']}:{c['line']}")
        print(f"      {c['body']}")

    # --- Step 3: Reviewer only marks errors (one block wrong) ---
    print("\n[3] Reviewer finds hallucination in fetch_orders — replies #ai-error")
    reviewer_reply = {
        "body": (
            "#ai-error reason=hallucination "
            "block_id=blk_demo_fetch "
            "detail=API orders.getAllV2() does not exist in our SDK"
        ),
        "in_reply_to": bot_comments[1]["block_id"],
    }
    print(f"    {reviewer_reply['body']}")

    # Merge bot comments + reviewer error into PR thread state
    # In real GitHub: error reply is a separate comment on the same thread.
    # For KPI #16 block-level: we count reviewed blocks from bot, and mark
    # blk_002 as error because reviewer replied on that thread.
    pr_comments = list(bot_comments)
    # Attach error tag to the fetch_orders block comment (thread resolution)
    pr_comments[1] = dict(pr_comments[1])
    pr_comments[1]["body"] = (
        pr_comments[1]["body"] + " | reviewer: #ai-error hallucination"
    )

    # --- Step 4: KPI #16 ---
    print("\n[4] KPI #16 calculation (open PR comments)")
    result = compute_kpi16(pr_comments)
    print(f"    Reviewed AI blocks (denominator): {result['reviewed_ai_blocks']}")
    print(f"    Error AI blocks (numerator)     : {result['error_ai_blocks']}")
    if result["kpi16_percent"] is not None:
        print(f"    KPI #16                         : {result['kpi16_percent']:.2f}%")
    else:
        print("    KPI #16                         : NOT COMPUTABLE")

    print("\n" + "-" * 72)
    print("Takeaway: reviewer tagged 1 error, not 3 functions.")
    print("Bot auto-tagged 3 AI blocks — zero manual work for denominator.")
    print("=" * 72)


if __name__ == "__main__":
    main()
