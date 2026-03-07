import Foundation

struct TurnRequestDTO: Codable {
    let sessionId: String
    let userMessage: String
    let dryRun: Bool
    let approvals: [String: Bool]

    enum CodingKeys: String, CodingKey {
        case sessionId = "session_id"
        case userMessage = "user_message"
        case dryRun = "dry_run"
        case approvals
    }
}

struct TurnResponseDTO: Codable {
    let assistantMessage: String
    let events: [EventDTO]

    enum CodingKeys: String, CodingKey {
        case assistantMessage = "assistant_message"
        case events
    }
}

struct EventDTO: Codable {
    let type: String
    let message: String
}

protocol BackendClientProtocol {
    func sendTurn(_ request: TurnRequestDTO) async throws -> TurnResponseDTO
    func streamTurn(sessionId: String, userMessage: String, dryRun: Bool) async throws -> [EventDTO]
}

final class BackendClient: BackendClientProtocol {
    private let baseURL: URL

    init(baseURL: URL = BackendClient.resolveBaseURL()) {
        self.baseURL = baseURL
    }

    static func resolveBaseURL() -> URL {
        if let configured = Bundle.main.object(forInfoDictionaryKey: "ORION_BACKEND_BASE_URL") as? String,
           let url = URL(string: configured) {
            return url
        }
        return URL(string: "http://localhost:8000")!
    }

    func sendTurn(_ request: TurnRequestDTO) async throws -> TurnResponseDTO {
        var urlRequest = URLRequest(url: baseURL.appendingPathComponent("/v1/session/turn"))
        urlRequest.httpMethod = "POST"
        urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
        urlRequest.httpBody = try JSONEncoder().encode(request)
        let (data, _) = try await URLSession.shared.data(for: urlRequest)
        return try JSONDecoder().decode(TurnResponseDTO.self, from: data)
    }

    func streamTurn(sessionId: String, userMessage: String, dryRun: Bool) async throws -> [EventDTO] {
        var comps = URLComponents(url: baseURL.appendingPathComponent("/v1/session/turn/stream"), resolvingAgainstBaseURL: false)
        comps?.queryItems = [
            URLQueryItem(name: "session_id", value: sessionId),
            URLQueryItem(name: "user_message", value: userMessage),
            URLQueryItem(name: "dry_run", value: dryRun ? "true" : "false"),
        ]
        guard let url = comps?.url else { return [] }
        let (bytes, _) = try await URLSession.shared.bytes(from: url)
        var events: [EventDTO] = []
        var currentEventType: String?

        for try await line in bytes.lines {
            if line.hasPrefix("event: ") {
                currentEventType = String(line.dropFirst(7))
            } else if line.hasPrefix("data: ") {
                guard let currentEventType, currentEventType != "done" else { continue }
                if let data = line.dropFirst(6).data(using: .utf8),
                   let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                   let message = obj["message"] as? String {
                    events.append(EventDTO(type: currentEventType, message: message))
                }
            }
        }
        return events
    }
}
