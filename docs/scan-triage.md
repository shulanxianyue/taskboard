# Scan triage

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|----|------|------|----------|-----------------------|----------|--------|----------|
| F1 | Bandit | B602 | app/routers/debug.py:14 | High / High | Fix | `shell=True` with an f-string: `/debug/ping?host=example.com;cat /etc/passwd` runs any shell command on the server. A list of arguments would avoid the shell, but a public API should not run commands on its server at all: the endpoint is removed (eliminate). | PR #17 |
| F2 | Bandit | B404 | app/routers/debug.py:3 | Low / High | Fix | Only a warning about `subprocess`; it disappears with F1 because the import is no longer needed. | PR #17 |
| F3 | Bandit | B307 | app/routers/debug.py:20 | Medium / High | Fix | `eval(expression)` executes any Python code sent by the caller (e.g. `__import__('os').system(...)`). A calculator is not a TaskBoard feature: the endpoint is removed (eliminate). | PR #17 |
| F4 | Bandit | B324 | app/routers/debug.py:25 | High / High | False positive | MD5 is only a cache key (ETag), it protects nothing. Made explicit in code with `hashlib.md5(..., usedforsecurity=False)` instead of `# nosec`. | PR #17 |
| F5 | Bandit | B105 | app/routers/debug.py:9 | Low / Medium | Fix | A secret must live in the environment (like `TASKBOARD_API_KEY` in session 3), never in code. The `/debug/admin` endpoint is removed too: a public endpoint must not tell anyone whether a guessed token is the admin one. | PR #17 |
| F6 | pip-audit | PYSEC-2026-1471, PYSEC-2026-1472, PYSEC-2026-1473, PYSEC-2026-1474, PYSEC-2026-1475 | requirements.txt | Not provided / High | Fix | Jinja2 is not used by the application (`app/` has no imports or references), so its vulnerable direct dependency is unnecessary and has been removed. The report's duplicate rows represent five distinct advisories for the same package. | Removed from requirements.txt |

**B101: why is `assert` a problem in application code but normal in tests?** Python removes `assert` statements when run with `-O`, so a security check written with `assert` disappears in production, while in pytest `assert` is the normal way to check results and tests never run with `-O`.

**B105 and the `-ll` threshold: would the CI gate have stopped the hardcoded token?** No: B105 is reported with low severity and `-ll` only fails on medium or higher. A secret scanner (gitleaks) is better placed to catch it.
EOF