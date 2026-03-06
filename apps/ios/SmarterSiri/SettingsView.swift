import SwiftUI

struct SettingsView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        Form {
            TextField("Assistant Name", text: $appState.preferences.assistantName)
            Toggle("Always ask before write actions", isOn: $appState.preferences.alwaysAskBeforeWrite)
            Toggle("Dry run by default", isOn: $appState.preferences.dryRunDefault)
        }
        .navigationTitle("Settings")
    }
}
