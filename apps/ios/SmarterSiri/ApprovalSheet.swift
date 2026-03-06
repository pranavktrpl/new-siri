import SwiftUI

struct ApprovalSheet: View {
    let actionDescription: String
    let onApprove: () -> Void
    let onDeny: () -> Void

    var body: some View {
        VStack(spacing: 16) {
            Text("Approval Needed")
                .font(.headline)
            Text(actionDescription)
            HStack {
                Button("Deny", action: onDeny)
                Button("Approve", action: onApprove)
            }
        }
        .padding()
    }
}
