import SwiftUI

struct ChatView: View {
    @EnvironmentObject var appState: AppState
    private let client: BackendClientProtocol = BackendClient()

    var body: some View {
        VStack {
            List(appState.messages) { msg in
                VStack(alignment: .leading) {
                    Text(msg.role).font(.caption).foregroundStyle(.secondary)
                    Text(msg.text)
                }
            }
            HStack {
                TextField("Ask Orion", text: $appState.draftInput)
                    .textFieldStyle(.roundedBorder)
                Button(appState.isRecording ? "Stop" : "Mic") {
                    appState.isRecording.toggle()
                }
                Button("Send") {
                    Task { await send() }
                }
            }
            .padding()
        }
    }

    private func send() async {
        let text = appState.draftInput
        guard !text.isEmpty else { return }
        appState.messages.append(ChatMessage(role: "You", text: text))
        appState.draftInput = ""
        do {
            let response = try await client.sendTurn(TurnRequestDTO(sessionId: "ios-session", userMessage: text, dryRun: appState.preferences.dryRunDefault, approvals: [:]))
            appState.messages.append(ChatMessage(role: "Orion", text: response.assistantMessage))
            appState.events.append(contentsOf: response.events.map { ExecutionEventItem(type: $0.type, message: $0.message) })
        } catch {
            appState.messages.append(ChatMessage(role: "System", text: "Failed to reach backend: \(error.localizedDescription)"))
        }
    }
}
