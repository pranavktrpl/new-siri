import XCTest
@testable import SmarterSiri

final class AppStateTests: XCTestCase {
    func testDefaultPreferenceSafetyEnabled() {
        let state = AppState()
        XCTAssertTrue(state.preferences.alwaysAskBeforeWrite)
    }
}
