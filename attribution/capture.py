"""
Simulates what an IDE hook (git-ai / Copilot extension) does when a developer
accepts an AI-generated code block.

In production this runs on the developer laptop at accept-time, NOT in CI.
"""
from __future__ import annotations

from attribution.models import AiBlock
from attribution.store import append_block


def record_ai_block(
    *,
    file_path: str,
    function_name: str,
    start_line: int,
    end_line: int,
    source_tool: str = "github-copilot",
    model: str = "gpt-4o",
) -> AiBlock:
    block = AiBlock.new(
        file_path=file_path,
        function_name=function_name,
        start_line=start_line,
        end_line=end_line,
        source_tool=source_tool,
        model=model,
    )
    append_block(block)
    return block
