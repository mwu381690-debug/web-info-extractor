# Project instructions (initial)

Build a small Python webpage information extractor for OSSDT assignment 3.
Use uv for environments and dependencies, requests for HTTP and beautifulsoup4
for HTML parsing. Keep reusable parsing separate from network requests.

Source belongs in src/web_info_extractor; tests will belong in tests/.
Use descriptive names, type hints and small functions. Preserve link order,
resolve relative URLs and retain HTTP(S) URLs only. Set request timeouts and
report network errors. Keep business code within 150 nonblank noncomment lines.

The Coding Agent must perform real incremental commits, never fabricate test
results or human review. Tests must use simulated HTTP responses, not live sites.
Do not store credentials. Update these instructions after quality tools exist.
