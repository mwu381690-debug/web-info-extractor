# Project instructions

Build a small Python webpage information extractor for OSSDT assignment 3.
Use uv for environments and dependencies, requests for HTTP and beautifulsoup4
for HTML parsing. Keep reusable parsing separate from network requests.

Source belongs in src/web_info_extractor; tests will belong in tests/.
Use descriptive names, type hints and small functions. Preserve link order,
resolve relative URLs and retain HTTP(S) URLs only. Set request timeouts and
report network errors. Keep business code within 150 nonblank noncomment lines.

The Coding Agent must perform real incremental commits, never fabricate test
results or human review. Tests must use simulated HTTP responses, not live sites.
Do not store credentials.

## Verified structure and commands

- src/web_info_extractor/__init__.py: PageInfo, parse_html, WebInfoExtractor, main.
- src/web_info_extractor/__main__.py: module entry point.
- tests/test_extractor.py: parsing, simulated HTTP, timeout/error and CLI tests.
- examples/page.html: reproducible sample HTML.
- Use Python 3.12+ and `uv sync --locked --no-editable`.
- On Windows Python 3.12, non-editable sync avoids .pth decoding problems in
  non-ASCII directories. Activate `.venv` before committing so Git finds hooks.
- `uv run --no-sync pytest --cov=web_info_extractor --cov-branch
  --cov-report=term-missing`: require 100% statements and at least 50% branches.
- Never exclude business lines to inflate coverage. Current tests cover every
  business statement and branch; preserve meaningful assertions.
- `uv run --no-sync ruff check .` and `uv run --no-sync ruff format --check .`.
- `uv run --no-sync pre-commit install` installs the real Git hook.
- `uv run --no-sync pre-commit run --all-files` runs both Ruff checks.
- Update tests when changing behavior. Tests must remain network independent.
- Record real failures and fixes. Distinguish Agent verification from student
  review; do not claim the student has reviewed code unless they actually have.
