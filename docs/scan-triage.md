# Scan triage

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|----|------|------|----------|-----------------------|----------|--------|----------|
| F1 | Bandit | B602 | app/routers/debug.py:14 | High / High | Fix | `shell=True` with an f-string: `/debug/ping?host=example.com;cat /etc/passwd` runs any shell command on the server. A list of arguments would avoid the shell, but a public API should not run commands on its server at all: the endpoint is removed (eliminate). | PR #17 |
| F2 | Bandit | B404 | app/routers/debug.py:3 | Low / High | Fix | Only a warning about `subprocess`; it disappears with F1 because the import is no longer needed. | PR #17 |
| F3 | Bandit | B307 | app/routers/debug.py:20 | Medium / High | Fix | `eval(expression)` executes any Python code sent by the caller. A calculator is not a TaskBoard feature: the endpoint is removed (eliminate). | PR #17 |
| F4 | Bandit | B324 | app/routers/debug.py:25 | High / High | False positive | MD5 is only a cache key (ETag), it protects nothing. Made explicit in code with `hashlib.md5(..., usedforsecurity=False)` instead of `# nosec`. | PR #17 |
| F5 | Bandit | B105 | app/routers/debug.py:9 | Low / Medium | Fix | A secret must live in the environment (like `TASKBOARD_API_KEY` in session 3), never in code. The `/debug/admin` endpoint is removed too: a public endpoint must not tell anyone whether a guessed token is the admin one. | PR #17 |
| F6 | pip-audit | PYSEC-2026-1471, PYSEC-2026-1472, PYSEC-2026-1473, PYSEC-2026-1474, PYSEC-2026-1475 | requirements.txt | Not provided / High | Fix | Jinja2 is not used by the application (`app/` has no imports or references), so its vulnerable direct dependency is unnecessary and has been removed. The report's duplicate rows represent five distinct advisories for the same package. | Removed from requirements.txt |
| F7 | gitleaks | taskboard-admin-token | app/routers/debug.py:9 (commit 73b53ee) | Secret in Git history | Accept | Fake token from the lab, never valid; a real one would have been revoked and replaced first. The value was removed from the code in Step 2 but stays in the history, so this single finding is recorded by its fingerprint in `.gitleaksignore`. | PR #17 |

**B101: why is `assert` a problem in application code but normal in tests?** Python removes `assert` statements when run with `-O`, so a security check written with `assert` disappears in production, while in pytest `assert` is the normal way to check results and tests never run with `-O`.

**B105 and the `-ll` threshold: would the CI gate have stopped the hardcoded token?** No: B105 is reported with low severity and `-ll` only fails on medium or higher. A secret scanner (gitleaks) is better placed to catch it.

**Secrets 1: why does the history scan find the token while the files scan does not?** The files scan only reads the files as they are now, and the token was removed in Step 2; the history scan reads every commit, and the Step 1 commit (73b53ee) still contains the token.

**Secrets 2: who can read that commit today?** Anyone who can see the repository, which is public: anyone on the Internet, plus every existing clone and fork, which keep the commit even if we change our history.

**Secrets 3: if the token were real, why would deleting the line or rewriting the history not be enough?** Deleting the line only changes future commits, and rewriting the history does not remove the copies already in clones, forks and caches, or in the hands of anyone who read it. The token must be revoked so it stops working, then replaced by a new one stored outside the code (environment or secrets store).

**Note on the gitleaks configuration:** with its default rules only, gitleaks 8.30.1 found nothing in the history: its `generic-api-key` rule ignores `tb_admin_...` because "admin" is in its stopword list (used to reduce false positives). We added a custom rule for our own token format in `.gitleaks.toml`, on top of the default rules. The files scan also reported about 200 findings in the local `.venv/` (test keys inside third-party libraries, never committed); `.venv` and tool caches are excluded with an allowlist in the same file.

**GitHub secret scanning: would it have recognised `tb_admin_...`?** No: GitHub recognises the formats of known providers (AWS, Stripe, GitHub tokens…), not a format we invented. Even gitleaks' generic rule missed it here. Each tool only knows the patterns it was given, so one tool alone leaves gaps: combine several scanners and write custom rules for our own token formats.
