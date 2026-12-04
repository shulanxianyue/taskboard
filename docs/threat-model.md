# TaskBoard threat model

## 1. Data flow diagram

```mermaid
flowchart LR
  subgraph internet [Internet]
    client[API client]
  end
  subgraph runtime [TaskBoard runtime]
    api([TaskBoard API])
    tasks[(Tasks data store<br/>in-memory)]
    logs[(Logs)]
  end
  subgraph delivery [Delivery chain]
    developer[Developer]
    repo[(Git repository)]
    ci[CI runner]
  end

  client -->|F1 requests| api
  api -->|F2 tasks| tasks
  api -->|F3 log lines| logs
  developer -->|F4 code| repo
  repo -->|F5 workflow| ci
  ci -.->|F6 deployment, not configured| api
```

| Flow | From → To | What moves | Crosses a boundary? |
| --- | --- | --- | --- |
| F1 | API client → TaskBoard API | Requests | Yes: Internet → TaskBoard runtime |
| F2 | TaskBoard API → Tasks data store | Tasks | No |
| F3 | TaskBoard API → Logs | Log lines | No |
| F4 | Developer → Git repository | Code | No |
| F5 | Git repository → CI runner | Workflow | No |
| F6 | CI runner → TaskBoard API | Deployment (not currently configured) | Yes: delivery chain → TaskBoard runtime |

## 2. Threats
| ID | Element | STRIDE | Threat | L | I | Risk | Response |
|----|---------|--------|--------|---|---|------|----------|
| T1 | F1 Client → API | S | Anyone on the Internet can call every endpoint: there is no authentication | 3 | 3 | 9 | Mitigate: API key (Step 4) |
| T2 | TaskBoard API | E | Any caller can delete another user's task: there is no ownership check | 3 | 3 | 9 | Mitigate: ownership check |
| T3 | F1 Client → API | D | An attacker floods `POST /tasks` until the in-memory store fills the memory and the service stops | 3 | 3 | 9 | Mitigate: rate limit |
| T4 | F4 Developer → Git repository | I | A developer commits a real `.env`; the public repository exposes the secret to everyone | 2 | 3 | 6 | Mitigate: `.gitignore` + secret scanning; if leaked, revoke and rotate the secret |
| T5 | Logs | R | A caller deletes a task and nothing is logged, so nobody can prove who did it | 3 | 2 | 6 | Mitigate: audit log |
| T6 | CI runner | T | A compromised third-party action runs malicious code in the pipeline | 1 | 3 | 3 | Mitigate: actions pinned by SHA |
| T7 | Git repository | T | A collaborator pushes unreviewed code directly to `main` | 1 | 3 | 3 | Mitigate: ruleset on `main` |
| T8 | CI runner | E | A malicious dependency uses the `GITHUB_TOKEN` to push code to the repository | 1 | 3 | 3 | Mitigate: `permissions: contents: read` |
| T9 | Tasks data store | I | A future database exposed with the default password lets anyone dump all tasks | 1 | 3 | 3 | Mitigate: private network, password from environment |
| T10 | TaskBoard API | I | Public `/docs` shows every endpoint and field to anyone | 3 | 1 | 3 | Accept |


## 3. Accepted risks
- T10: the API is already documented in the public repository; review before the first real deployment.