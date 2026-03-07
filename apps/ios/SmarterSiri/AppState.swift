import Foundation

final class AppState: ObservableObject {
    @Published var onboardingComplete = false
    @Published var messages: [ChatMessage] = []
    @Published var events: [ExecutionEventItem] = []
    @Published var preferences = UserPreferencesModel()
    @Published var draftInput = ""
    @Published var isRecording = false
    @Published var calendarPermissionGranted = false
    @Published var contactsPermissionGranted = false
    @Published var locationPermissionGranted = false

    let calendarService: CalendarServiceProtocol
    let contactsService: ContactsServiceProtocol
    let locationService: LocationServiceProtocol
    let weatherService: WeatherServiceProtocol

    init(
        calendarService: CalendarServiceProtocol = EventKitCalendarService(),
        contactsService: ContactsServiceProtocol = AppleContactsService(),
        locationService: LocationServiceProtocol = AppleLocationService(),
        weatherService: WeatherServiceProtocol = AppleWeatherService()
    ) {
        self.calendarService = calendarService
        self.contactsService = contactsService
        self.locationService = locationService
        self.weatherService = weatherService
    }
}

struct ChatMessage: Identifiable {
    let id = UUID()
    let role: String
    let text: String
}

struct ExecutionEventItem: Identifiable {
    let id = UUID()
    let type: String
    let message: String
}

struct UserPreferencesModel {
    var assistantName: String = "Orion"
    var alwaysAskBeforeWrite: Bool = true
    var dryRunDefault: Bool = false
}
