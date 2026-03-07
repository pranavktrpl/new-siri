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
}

final class BackendClient: BackendClientProtocol {
    private let baseURL = URL(string: "http://localhost:8000")!

    func sendTurn(_ request: TurnRequestDTO) async throws -> TurnResponseDTO {
        var urlRequest = URLRequest(url: baseURL.appendingPathComponent("/v1/session/turn"))
        urlRequest.httpMethod = "POST"
        urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")
        urlRequest.httpBody = try JSONEncoder().encode(request)
        let (data, _) = try await URLSession.shared.data(for: urlRequest)
        return try JSONDecoder().decode(TurnResponseDTO.self, from: data)
    }
}
