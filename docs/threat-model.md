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
  ci -.->|F6 deployment (not currently configured)| api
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

## 3. Accepted risks