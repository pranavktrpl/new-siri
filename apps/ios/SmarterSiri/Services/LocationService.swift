import Foundation
import CoreLocation
import MapKit

protocol LocationServiceProtocol {
    func requestLocationPermission() async -> Bool
    func currentLocation() async -> CLLocation?
    func searchPlaces(query: String) async throws -> [MKMapItem]
    func travelTime(from: CLLocationCoordinate2D, to: CLLocationCoordinate2D) async throws -> TimeInterval?
}

final class AppleLocationService: NSObject, LocationServiceProtocol, CLLocationManagerDelegate {
    private let manager = CLLocationManager()
    private var permissionContinuation: CheckedContinuation<Bool, Never>?

    override init() {
        super.init()
        manager.delegate = self
    }

    func requestLocationPermission() async -> Bool {
        if manager.authorizationStatus == .authorizedWhenInUse || manager.authorizationStatus == .authorizedAlways {
            return true
        }
        return await withCheckedContinuation { continuation in
            permissionContinuation = continuation
            manager.requestWhenInUseAuthorization()
        }
    }

    func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        guard let continuation = permissionContinuation else { return }
        let status = manager.authorizationStatus
        continuation.resume(returning: status == .authorizedAlways || status == .authorizedWhenInUse)
        permissionContinuation = nil
    }

    func currentLocation() async -> CLLocation? {
        manager.requestLocation()
        return manager.location
    }

    func searchPlaces(query: String) async throws -> [MKMapItem] {
        let request = MKLocalSearch.Request()
        request.naturalLanguageQuery = query
        let response = try await MKLocalSearch(request: request).start()
        return response.mapItems
    }

    func travelTime(from: CLLocationCoordinate2D, to: CLLocationCoordinate2D) async throws -> TimeInterval? {
        let req = MKDirections.Request()
        req.source = MKMapItem(placemark: MKPlacemark(coordinate: from))
        req.destination = MKMapItem(placemark: MKPlacemark(coordinate: to))
        req.transportType = .automobile
        let route = try await MKDirections(request: req).calculate()
        return route.routes.first?.expectedTravelTime
    }
}
