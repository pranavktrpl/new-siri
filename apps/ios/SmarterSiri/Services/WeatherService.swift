import Foundation
#if canImport(WeatherKit)
import WeatherKit
import CoreLocation
#endif

struct WeatherSummary {
    let description: String
    let temperatureC: Double
}

protocol WeatherServiceProtocol {
    func currentWeather(latitude: Double, longitude: Double) async throws -> WeatherSummary
}

final class AppleWeatherService: WeatherServiceProtocol {
    #if canImport(WeatherKit)
    private let service = WeatherService.shared
    #endif

    func currentWeather(latitude: Double, longitude: Double) async throws -> WeatherSummary {
        #if canImport(WeatherKit)
        let location = CLLocation(latitude: latitude, longitude: longitude)
        let weather = try await service.weather(for: location)
        return WeatherSummary(
            description: weather.currentWeather.condition.description,
            temperatureC: weather.currentWeather.temperature.value
        )
        #else
        return WeatherSummary(description: "WeatherKit unavailable in this build environment", temperatureC: 0)
        #endif
    }
}
