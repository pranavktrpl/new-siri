import SwiftUI

struct MainTabView: View {
    var body: some View {
        TabView {
            ChatView().tabItem { Label("Chat", systemImage: "message") }
            PlanLogView().tabItem { Label("Plan", systemImage: "list.bullet.rectangle") }
            NotesView().tabItem { Label("Notes", systemImage: "note.text") }
            SettingsView().tabItem { Label("Settings", systemImage: "gear") }
        }
    }
}
