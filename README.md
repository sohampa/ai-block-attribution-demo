# AI Block Attribution Demo (KPI #16 — Option 1)

Standalone example repo showing how to **avoid manual reviewer tagging** for KPI #16.

Instead of asking reviewers to tag every AI function, this demo:

1. **Captures** AI-generated blocks when the developer accepts AI output (IDE hook simulation).
2. **Stores** attribution in `.ai-attribution/blocks.jsonl`.
3. **Posts** one `#ai-block-reviewed` comment per block when a PR opens (GitHub Action).
4. **Lets reviewers** reply with `#ai-error` only when a block is wrong.
5. **Computes** KPI #16 from open-PR comments.

This folder is **separate from `kpi-verify`** — it is a reference implementation you can copy into a real app repo.

---

## Folder layout

```
ai-block-attribution-demo/
  README.md
  requirements.txt
  demo_run.py                    # Local end-to-end simulation (no GitHub needed)
  attribution/
    capture.py                   # Simulates IDE hook on AI accept
    store.py                     # Read/write blocks.jsonl
    models.py                      # Block dataclass + comment formatting
  github/
    post_blocks.py               # Build PR review comments from manifest
    compute_kpi16.py             # Same logic as kpi-verify KPI #16 script
  sample-app/
    orders_service.py            # Example file with mixed human + AI code
  .ai-attribution/
    blocks.jsonl                 # Generated attribution ledger (demo data)
  .github/workflows/
    ai-block-tagger.yml          # Posts block comments on PR open/sync
```

---

## Quick start (local demo, no GitHub token)

```bash
cd D:\Soham-workspace\KPI\ai-block-attribution-demo
pip install -r requirements.txt
python demo_run.py
```

This prints:

- AI blocks captured from a simulated Copilot session
- Auto-generated `#ai-block-reviewed` PR comments (what the bot would post)
- A simulated reviewer marking one block with `#ai-error`
- KPI #16 result: `(rejected blocks / reviewed blocks) × 100`

---

## How it works in production

### 1) Developer machine — capture on AI accept

When Copilot/Cursor/Claude Code accepts a suggestion, a hook calls something like:

```python
from attribution.capture import record_ai_block

record_ai_block(
    file_path="src/orders_service.py",
    function_name="fetch_orders",
    start_line=60,
    end_line=85,
    source_tool="github-copilot",
    model="gpt-4o",
)
```

This appends one line to `.ai-attribution/blocks.jsonl`.

**In production:** replace `capture.py` with [git-ai](https://github.com/wustve/git-ai) or Agent Blame hooks that write git notes; export to the same JSONL format in CI.

### 2) PR opened — GitHub Action posts block comments

Workflow: `.github/workflows/ai-block-tagger.yml`

On `pull_request` `opened` / `synchronize`:

- Reads `.ai-attribution/blocks.jsonl` for blocks in the PR diff
- Posts one comment per block:

```text
[AI-BLOCK] #ai-block-reviewed block_id=blk_002 function=fetch_orders lines=60-85 source=github-copilot
```

### 3) Reviewer — only marks errors

Reviewer replies on the bot comment thread (not on every function manually):

```text
#ai-error reason=hallucination detail=API orders.getAllV2() does not exist
```

### 4) KPI job — weekly

Run `github/compute_kpi16.py` (or your `kpi_16_*.py` in kpi-verify) against open PR comments.

---

## Dummy example (3 AI functions)

| Block | Function | Reviewer action | Counts for KPI #16 |
|-------|----------|-----------------|-------------------|
| blk_001 | validate_input | OK | Denominator +1 |
| blk_002 | fetch_orders | `#ai-error` (hallucinated API) | Denominator +1, Numerator +1 |
| blk_003 | calculate_tax | OK | Denominator +1 |

**KPI #16 = (1 ÷ 3) × 100 = 33.33%**

Reviewer tagged **one** error — not all three functions.

---

## Wiring into your real repo

1. Copy `attribution/` and `.github/workflows/ai-block-tagger.yml` into your app repo.
2. Install git-ai (or your IDE attribution hook) on developer machines.
3. Add a CI step to export git notes → `blocks.jsonl` before the tagger workflow runs.
4. Point `kpi-verify/kpi_16_ai_output_hallucination_error_rate.py` at the same repo — it already counts `#ai-block-reviewed` and `#ai-error` tags on open PRs.

---

## Secrets for real GitHub posting

Set in repo secrets:

- `GITHUB_TOKEN` — provided by Actions (needs `pull-requests: write`)
- Or a PAT with `repo` scope if posting from an external runner

The demo uses `demo_run.py` with **mock** comments so you can learn the flow without tokens.
