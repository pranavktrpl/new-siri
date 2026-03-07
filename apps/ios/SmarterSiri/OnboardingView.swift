import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        VStack(spacing: 16) {
            Text("Welcome to Orion")
                .font(.largeTitle)
            Text("Voice-first assistant with approvals and audit trail.")
                .multilineTextAlignment(.center)
            Button("Continue") {
                appState.onboardingComplete = true
            }
            .buttonStyle(.borderedProminent)
        }
        .padding()
    }
}
