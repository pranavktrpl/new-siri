# Local Mac + iPhone Runbook

This guide explains exactly how to run Orion Assistant backend locally, connect the iOS app in Xcode, test on Simulator/device, and deploy to an iPhone for V1 validation.

## 1) Prerequisites (Mac)

- macOS Sonoma or newer recommended.
- Xcode 15+ installed from the App Store.
- Command line tools enabled:
  - `xcode-select --install`
- Python 3.10+ available.
- A free Apple ID added in Xcode (`Xcode > Settings > Accounts`).

## 2) Clone + Backend Setup

```bash
git clone <your-fork-or-origin-url> new-siri
cd new-siri
./scripts/bootstrap
./scripts/migrate
./scripts/test
```

Run backend in terminal tab A:

```bash
./scripts/run-backend
```

Validate from terminal tab B:

```bash
./examples/curl_demo.sh
```

Expected: JSON response containing `assistant_message`, `plan`, and `events`.

Health check:

```bash
curl -sS http://localhost:8000/healthz
```

Optional stream check:

```bash
curl -N "http://localhost:8000/v1/session/turn/stream?session_id=sess-demo&user_message=weather%20near%20IIT%20Delhi"
```

Expected: `text/event-stream` events ending with `event: done`.

## 3) Create/Open iOS Project in Xcode

This repo includes the Swift source tree and a checked-in Xcode project/workspace (`apps/ios/OrionAssistant.xcodeproj`, `apps/ios/OrionAssistant.xcworkspace`).

1. Open `apps/ios/OrionAssistant.xcworkspace` in Xcode.
2. Select the `OrionAssistant` target.
3. Set your Team + unique Bundle Identifier in Signing & Capabilities.
4. Confirm `SmarterSiri/Info.plist` is used by the target.
5. Build once to verify indexing and target membership.

## 4) Configure Backend URL for Simulator vs Device

`BackendClient` resolves backend URL from `SmarterSiri/Info.plist` key `ORION_BACKEND_BASE_URL` (default `http://localhost:8000` for Simulator).

For physical iPhone testing:

1. Find Mac LAN IP, e.g. `192.168.1.42`.
2. Edit `apps/ios/SmarterSiri/Info.plist` and set `ORION_BACKEND_BASE_URL` to `http://192.168.1.42:8000`.
3. Ensure Mac firewall allows inbound on port 8000.
4. Keep iPhone and Mac on same Wi‑Fi network.

## 5) Run on Simulator (First Validation)

1. Select an iPhone simulator in Xcode.
2. Build and run.
3. Tap through onboarding.
4. On chat screen, test required flows:
   - Lunch + reminder flow (should request approval for writes in backend events).
   - Weather + traffic flow.
   - Note creation flow.
5. Verify Plan tab shows execution events.

## 6) Run on Physical iPhone (Development Build)

1. Connect iPhone via cable (or same-network wireless debugging).
2. In Xcode target `Signing & Capabilities`:
   - Choose your Team.
   - Set a unique Bundle Identifier.
3. On iPhone, trust developer certificate if prompted.
4. Build and run to iPhone.
5. Re-run the same V1 flows and verify behavior.

## 7) Voice + Permissions Testing Checklist (Mac/iPhone)

- Microphone prompt appears and state toggles on mic button.
- Cancellation/interrupt transitions do not deadlock UI.
- Approval-required actions are not silently executed.
- Dry-run mode avoids write-side effects.

## 8) Optional: Converting Mock Integrations to Real iOS APIs

For production hardening on macOS/Xcode:

- Calendar/reminders: EventKit adapters.
- Contacts: Contacts framework adapters.
- Location/maps: CoreLocation + MapKit adapters.
- Weather: WeatherKit adapter.

Keep interfaces stable; replace mock implementations behind protocols.

## 9) Deploying Beyond Local Device (TestFlight Path)

1. Create App Store Connect app record.
2. Archive in Xcode (`Product > Archive`).
3. Upload to App Store Connect.
4. Add internal testers in TestFlight.
5. Validate permission copy, onboarding clarity, approval flow UX.

## 10) Troubleshooting

- If app cannot reach backend on device:
  - Verify backend binds `0.0.0.0`.
  - Verify using Mac LAN IP (not localhost).
  - Verify firewall/network routing.
- If signing fails:
  - Recheck Team selection and unique bundle ID.
- If tests fail:
  - Re-run `./scripts/test` and inspect `services/agent-backend/tests/`.
