# Orion Assistant

Orion Assistant is an iOS-native, voice-first personal assistant that uses a backend orchestrator with typed tools, approval gates, and audit logs. It is designed to feel like a smarter Siri while staying fully App Store-compliant and based on public APIs.

## Architecture (V1)

```text
+---------------------+         HTTPS          +-----------------------------+
| iOS SwiftUI Client  | <--------------------> | Python Agent Backend       |
| - Chat + Voice UI   |                        | - Planner/Executor loop     |
| - Plan/Activity UI  |                        | - MCP server bridge         |
| - Approval Sheets   |                        | - Confirmation policy       |
| - Preferences store |                        | - Dry-run + event log       |
+----------+----------+                        +------+----------------------+
           |                                           |
           | local storage                              | provider interfaces
           v                                           v
+---------------------+                     +------------------------------+
| Preferences/History |                     | Mock LLM + Tool Adapters     |
| (on-device)         |                     | (Calendar/Contacts/Weather/  |
+---------------------+                     | Notes/Location/WebSearch)    |
                                            +------------------------------+
```

## Repository Layout

- `apps/ios/` — SwiftUI app source plus checked-in Xcode project/workspace.
- `services/agent-backend/` — Python orchestration service.
- `shared/contracts/` — Versioned JSON tool and event contracts.
- `docs/` — product, architecture, security, status, and handoff docs.
- `docs/LOCAL_MAC_AND_IPHONE_RUNBOOK.md` — step-by-step macOS setup, simulator/device testing, and deployment workflow.
- `scripts/` — bootstrap/test/run helpers.
- `fixtures/` — demo requests/responses.

## Implemented Features

- Typed backend `/v1/session/start`, `/v1/session/turn`, `/v1/session/history`, and `/healthz` endpoints.
- Planner + executor loop with retry/re-plan behavior and execution events routed through an MCP tool server bridge.
- Tool registry with interfaces for calendar, contacts, weather, notes, location/maps, and web search.
- Confirmation policy with write-action gate and dry-run simulation.
- SQLite persistence with schema migrations for sessions, turns, and execution events.
- Mock LLM provider with deterministic demo plans for required flows.
- iOS SwiftUI V1 skeleton:
  - onboarding
  - chat screen
  - microphone/voice state abstraction
  - plan/activity log screen
  - settings/privacy screen
  - approval sheet
  - notes screen
  - backend client + local preference store.
- Backend unit tests for planner/executor/tool routing/safety.

## Limitations

- iOS compilation/signing is not runnable in this Linux sandbox.
- iOS backend URL is configurable via `ORION_BACKEND_BASE_URL` in `Info.plist` for device testing.
- Real Apple framework integrations (EventKit/Contacts/WeatherKit/CoreLocation) are represented by protocol-driven adapters and mocked execution paths.
- SSE endpoint is available for streaming execution events (`/v1/session/turn/stream`), with JSON turn endpoint retained for compatibility.

## Quickstart

```bash
./scripts/bootstrap
./scripts/migrate
./scripts/test
./scripts/run-backend
```

Then call endpoints via `examples/curl_demo.sh`.

## Sandbox Assumptions

- No host macOS changes.
- No global package installs.
- Repo-local Python virtualenv.

## Credentials

- No credentials required for mock mode (default).
- Future real providers should be configured through `.env` values.

## Security/Privacy Notes

- Write operations default to requiring approval.
- Dry-run mode allows previewing actions without executing tools.
- Session events are auditable and include rationale + outcome for each step.
