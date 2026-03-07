import SwiftUI

struct NotesView: View {
    @State private var noteTitle = ""
    @State private var noteBody = ""

    var body: some View {
        Form {
            TextField("Title", text: $noteTitle)
            TextEditor(text: $noteBody)
                .frame(height: 180)
            Button("Save Local Note") {}
        }
        .navigationTitle("Notes")
    }
}
