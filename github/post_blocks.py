"""
Builds the PR review comments a CI bot would post from the attribution ledger.

In production: call GitHub REST API
  POST /repos/{owner}/{repo}/pulls/{pull_number}/reviews
  or POST /repos/{owner}/{repo}/issues/{issue_number}/comments
"""
from __future__ import annotations

from attribution.models import AiBlock
from attribution.store import load_blocks


def blocks_for_file(blocks: list[AiBlock], file_path: str) -> list[AiBlock]:
    return [b for b in blocks if b.file_path.replace("\\", "/") == file_path.replace("\\", "/")]


def build_pr_comments(file_paths: list[str] | None = None) -> list[dict]:
    """
    Returns mock PR comments — one per AI block.
    Each comment body includes #ai-block-reviewed (KPI #16 denominator).
    """
    blocks = load_blocks()
    if file_paths:
        wanted = {p.replace("\\", "/") for p in file_paths}
        blocks = [b for b in blocks if b.file_path.replace("\\", "/") in wanted]

    comments = []
    for block in blocks:
        comments.append({
            "block_id": block.block_id,
            "function": block.function_name,
            "body": block.reviewed_comment_body(),
            "path": block.file_path,
            "line": block.start_line,
        })
    return comments


def format_github_issue_comment(block: AiBlock) -> str:
    return block.reviewed_comment_body()
