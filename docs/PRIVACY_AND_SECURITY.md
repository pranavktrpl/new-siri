# Privacy and Security

## Permission Rationale
- Microphone: push-to-talk voice input.
- Speech synthesis: spoken responses.
- Calendar/Reminders/Contacts/Location: only when tool-specific tasks require them.

## Local Data Storage
- Preferences and lightweight history are stored locally on-device.
- V1 backend mock mode avoids persistent cloud memory by default.

## Confirmation Model
- Writes require confirmation by default (`always_ask_before_write=true`).
- Per-turn dry-run simulates actions without tool side effects.

## Secrets Handling
- `.env.example` only; no secrets in source control.
- Provider keys loaded from environment in future integrations.

## Threat Model Highlights
- Prompt injection from web results:
  - mitigated by tool scoping, output sanitization, and policy gates.
- Unintended write actions:
  - mitigated by approval checks and dry-run support.
- Data leakage:
  - minimized by local storage defaults and explicit permission prompts.
