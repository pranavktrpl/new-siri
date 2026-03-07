# Implementation Status

## Fully Implemented
- Python backend endpoints for session start and turn execution.
- Typed planner/executor loop with mock LLM provider.
- Tool registry + six required tool interfaces, mediated through an MCP bridge server.
- Confirmation policy and dry-run execution path.
- Backend tests for planner/executor/routing.
- iOS SwiftUI app skeleton with major V1 screens and core view model wiring.
- Core docs and handoff package.

## Partially Implemented
- iOS voice pipeline wired as abstraction with mock behavior.
- iOS approvals and activity log integrated in app state, pending runtime validation on macOS/Xcode.
- Streaming model represented logically, transport currently non-streaming JSON.

## Mocked
- Calendar/contacts/location/weather/route/web integrations through mock providers in sandbox mode.
- LLM planning through deterministic mock provider.

## Blocked by Environment
- Building/running iOS app, signing, and simulator validation (requires macOS/Xcode).
- Real Apple framework permission workflows cannot be executed in Linux sandbox.
