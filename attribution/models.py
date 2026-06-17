from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import uuid


@dataclass
class AiBlock:
    block_id: str
    file_path: str
    function_name: str
    start_line: int
    end_line: int
    source_tool: str
    model: str
    captured_at: str

    @staticmethod
    def new(
        *,
        file_path: str,
        function_name: str,
        start_line: int,
        end_line: int,
        source_tool: str,
        model: str,
    ) -> AiBlock:
        return AiBlock(
            block_id=f"blk_{uuid.uuid4().hex[:8]}",
            file_path=file_path,
            function_name=function_name,
            start_line=start_line,
            end_line=end_line,
            source_tool=source_tool,
            model=model,
            captured_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_json_line(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=True)

    @staticmethod
    def from_json_line(line: str) -> AiBlock:
        data = json.loads(line)
        return AiBlock(**data)

    def reviewed_comment_body(self) -> str:
        """PR comment the bot posts — denominator tag for KPI #16."""
        return (
            f"[AI-BLOCK] #ai-block-reviewed "
            f"block_id={self.block_id} "
            f"function={self.function_name} "
            f"lines={self.start_line}-{self.end_line} "
            f"source={self.source_tool} "
            f"model={self.model} "
            f"file={self.file_path}"
        )
