# Security requirements

## SR-1 · Every /tasks request is authenticated

- Threat: T1 (spoofing, risk 9)
- Requirement: Every request to `/tasks` or `/tasks/{task_id}` must carry a valid API key in the `X-API-Key` header. Missing or invalid keys return status 401 and no task data. If the server has no configured API key, every `/tasks` request returns 503.
- ASVS 5.0: V6 Authentication
- Verified by: not yet (planned for session 4)
- Abuse story: As an anonymous attacker, I send `GET /tasks` without an API key so that I can read every task. Expected result: 401 and no task data.

## SR-2 · Callers can only modify their own tasks

- Threat: T2 (elevation of privilege, risk 9)
- Requirement: The server assigns each created task to the API key used for the create request. For `PATCH /tasks/{task_id}` and `DELETE /tasks/{task_id}`, a caller whose key differs from the task owner receives 403 and the task remains unchanged or present. `GET /tasks/{task_id}` also requires the caller to own the task or returns 403. Listing `GET /tasks` returns only tasks owned by the caller.
- ASVS 5.0: V8 Authorization
- Verified by: not yet (planned for session 5)
- Abuse story: As a different authenticated user, I try to `DELETE /tasks/1` for a task owned by another API key so that I can remove that user's task. Expected result: 403 and the task still exists.

## SR-3 · Task creation is rate limited

- Threat: T3 (denial of service, risk 9)
- Requirement: A client is allowed at most 10 `POST /tasks` requests in a rolling 60-second period per source IP address. The 11th request in that period returns 429 and includes `Retry-After` in seconds. Requests made after the period expires are accepted normally.
- ASVS 5.0: V4 API and Web Service
- Verified by: not yet (planned for session 5)
- Abuse story: As an abusive automated client, I send 11 task-create requests from the same IP within 60 seconds so that I can exhaust the in-memory store. Expected result: the 11th request returns 429 with `Retry-After`.

## SR-4 · Real secrets are never committed

- Threat: T4 (information disclosure, risk 6)
- Requirement: A real `.env` file, private key, API key, password, or token must not appear in the Git working tree or repository history. `.env` must be included in `.gitignore`, and secret-scanning must reject pull requests that add a real secret. A leaked secret must be documented as revoked and rotated before it is used again.
- ASVS 5.0: V14 Data Protection
- Verified by: manual review
- Abuse story: As a malicious developer, I commit a file containing a live API key so that I can expose it publicly. Expected result: secret scanning rejects the commit or pull request, and no live secret remains in repository history.

## SR-5 · Task deletion is audited

- Threat: T5 (repudiation, risk 6)
- Requirement: Every successful `DELETE /tasks/{task_id}` request must create one audit-log entry containing the UTC timestamp, caller identity, HTTP method, request path, task ID, and result `deleted`. The entry must be written before the deletion response is returned. A missing or unwritable audit target must cause the API to return 500 rather than falsely report a successful deletion.
- ASVS 5.0: V16 Security Logging and Error Handling
- Verified by: not yet (planned for session 5)
- Abuse story: As a task owner who denies deleting a task, I call `DELETE /tasks/1` so that I can later claim I never did it. Expected result: the API returns 204 and the audit log contains a matching caller, task ID, timestamp, and `deleted` result.