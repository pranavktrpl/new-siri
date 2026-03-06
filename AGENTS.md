# Repository Agent Instructions

## Scope
These instructions apply to the entire repository.

## Safety + Environment
- Never modify host OS/global tooling.
- Keep all changes repo-scoped.
- Use public APIs only for iOS integrations.
- Do not implement arbitrary app-control/CUA behavior.

## Coding Conventions
- Keep modules focused and typed.
- Prefer protocol/interface-based boundaries for tools/providers.
- Default write actions to explicit confirmation.
- Keep docs honest about mocked vs real capabilities.

## Test + Run
- Bootstrap environment: `./scripts/bootstrap`
- Run tests: `./scripts/test`
- Run backend: `./scripts/run-backend`

## V2 Priorities
- SSE streaming tokens/events end-to-end.
- Real Apple framework adapters on macOS/Xcode.
- Optional cloud LLM provider integration with secure key management.
- Expanded memory and semantic retrieval.
