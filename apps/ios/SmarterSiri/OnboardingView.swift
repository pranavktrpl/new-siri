import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject var appState: AppState
    @State private var isRequestingPermissions = false
    @State private var permissionError: String?

    var body: some View {
        VStack(spacing: 16) {
            Text("Welcome to Orion")
                .font(.largeTitle)
            Text("Voice-first assistant with approvals, logs, and permission-aware native tools.")
                .multilineTextAlignment(.center)

            VStack(alignment: .leading, spacing: 8) {
                Label("Calendar: \(appState.calendarPermissionGranted ? "Granted" : "Not granted")", systemImage: "calendar")
                Label("Contacts: \(appState.contactsPermissionGranted ? "Granted" : "Not granted")", systemImage: "person.crop.circle")
                Label("Location: \(appState.locationPermissionGranted ? "Granted" : "Not granted")", systemImage: "location")
            }
            .font(.footnote)

            if let permissionError {
                Text(permissionError)
                    .foregroundColor(.red)
                    .font(.footnote)
            }

            Button(isRequestingPermissions ? "Requesting..." : "Grant Permissions") {
                Task { await requestPermissions() }
            }
            .buttonStyle(.bordered)
            .disabled(isRequestingPermissions)

            Button("Continue") {
                appState.onboardingComplete = true
            }
            .buttonStyle(.borderedProminent)
        }
        .padding()
    }

    private func requestPermissions() async {
        isRequestingPermissions = true
        permissionError = nil
        do {
            appState.calendarPermissionGranted = try await appState.calendarService.requestAccess()
            appState.contactsPermissionGranted = try await appState.contactsService.requestAccess()
            appState.locationPermissionGranted = await appState.locationService.requestLocationPermission()
        } catch {
            permissionError = error.localizedDescription
        }
        isRequestingPermissions = false
    }
}
