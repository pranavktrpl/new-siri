# Orion Assistant Architecture

## Why Python HTTP server + SwiftUI
- A lightweight Python HTTP server keeps the backend runnable in constrained environments while preserving typed internal contracts.
- **SwiftUI** enables modern reactive iOS UI with clean state-driven screens.

## iOS App Architecture
- `AppState`: shared observable state for session, messages, plan events, and settings.
- `BackendClient`: async HTTP client for turn execution.
- `VoiceController` abstraction: push-to-talk state and cancellation hooks.
- Feature screens:
  - Onboarding
  - Chat
  - Plan/Activity Log
  - Notes
  - Settings/Privacy
- `PreferenceStore`: local persistence for assistant profile and safety preferences.

## Backend Architecture
- `api/routes.py`: versioned JSON endpoint handlers (`/v1/session/start`, `/v1/session/turn`, `/v1/session/history`, `/healthz`).
- `core/planner.py`: converts user input and context into an executable plan.
- `core/executor.py`: executes steps, forwards tool calls through MCP server, collects events, retries on failures.
- `core/policy.py`: write-action confirmation + dry-run simulation.
- `tools/registry.py`: typed tool dispatching and safety metadata.
- `mcp/server.py`: Model Context Protocol-style bridge layer between executor and tool handlers.
- `providers/llm.py`: provider interface + mock implementation.
- `storage/db.py`: SQLite persistence and migration runner.

## Agent Loop
1. Receive turn request (message, settings, context).
2. Planner requests a plan from LLM provider.
3. Executor iterates steps:
   - evaluate policy
   - request approval when needed
   - execute tool call or simulate in dry-run
   - append execution events
4. If step fails, trigger bounded re-plan attempt.
5. Return assistant response + plan + event log, with optional SSE event stream endpoint.

## Tool Contracts
Shared JSON schemas define:
- `ToolCall`
- `PlanStep`
- `ExecutionEvent`
- `TurnRequest` / `TurnResponse`

## Safety Model
- Classification: read vs write actions.
- Global default: always ask before write actions.
- Per-turn `dry_run` forces simulation path.
- Event trail captures policy decisions and user confirmations.

## Memory Model
- Short-term memory: in-session messages and recent events.
- Long-term preferences: device-local settings store.
- V1 does not persist cloud memory by default.

## Why no CUA in V1
iOS platform and App Store compliance strongly favor lawful, permission-gated APIs. Orion executes actions through typed tools and approved frameworks only, avoiding brittle and non-compliant arbitrary UI automation.
