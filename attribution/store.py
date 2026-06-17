from __future__ import annotations

from pathlib import Path

from attribution.models import AiBlock

DEFAULT_LEDGER = Path(__file__).resolve().parent.parent / ".ai-attribution" / "blocks.jsonl"


def append_block(block: AiBlock, ledger_path: Path | None = None) -> None:
    path = ledger_path or DEFAULT_LEDGER
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(block.to_json_line() + "\n")


def load_blocks(ledger_path: Path | None = None) -> list[AiBlock]:
    path = ledger_path or DEFAULT_LEDGER
    if not path.exists():
        return []
    blocks: list[AiBlock] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            blocks.append(AiBlock.from_json_line(line))
    return blocks


def reset_ledger(ledger_path: Path | None = None) -> None:
    path = ledger_path or DEFAULT_LEDGER
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")
