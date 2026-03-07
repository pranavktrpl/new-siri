import SwiftUI

struct PlanLogView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        List(appState.events) { event in
            VStack(alignment: .leading) {
                Text(event.type).font(.caption).foregroundStyle(.secondary)
                Text(event.message)
            }
        }
        .navigationTitle("Execution Log")
    }
}
