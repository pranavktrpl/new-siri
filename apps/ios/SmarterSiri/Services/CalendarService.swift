import Foundation
import EventKit

protocol CalendarServiceProtocol {
    func requestAccess() async throws -> Bool
    func createEvent(title: String, start: Date, end: Date, notes: String?) async throws -> String
}

final class EventKitCalendarService: CalendarServiceProtocol {
    private let store = EKEventStore()

    func requestAccess() async throws -> Bool {
        try await withCheckedThrowingContinuation { continuation in
            store.requestFullAccessToEvents { granted, error in
                if let error { continuation.resume(throwing: error); return }
                continuation.resume(returning: granted)
            }
        }
    }

    func createEvent(title: String, start: Date, end: Date, notes: String?) async throws -> String {
        let event = EKEvent(eventStore: store)
        event.title = title
        event.startDate = start
        event.endDate = end
        event.notes = notes
        event.calendar = store.defaultCalendarForNewEvents
        try store.save(event, span: .thisEvent)
        return event.eventIdentifier
    }
}
