import Foundation
import Contacts

struct ContactRecord: Identifiable {
    let id: String
    let givenName: String
    let familyName: String
    let phone: String?
}

protocol ContactsServiceProtocol {
    func requestAccess() async throws -> Bool
    func search(query: String) async throws -> [ContactRecord]
}

final class AppleContactsService: ContactsServiceProtocol {
    private let store = CNContactStore()

    func requestAccess() async throws -> Bool {
        try await withCheckedThrowingContinuation { continuation in
            store.requestAccess(for: .contacts) { granted, error in
                if let error { continuation.resume(throwing: error); return }
                continuation.resume(returning: granted)
            }
        }
    }

    func search(query: String) async throws -> [ContactRecord] {
        let keys: [CNKeyDescriptor] = [
            CNContactIdentifierKey as CNKeyDescriptor,
            CNContactGivenNameKey as CNKeyDescriptor,
            CNContactFamilyNameKey as CNKeyDescriptor,
            CNContactPhoneNumbersKey as CNKeyDescriptor,
        ]
        let predicate = CNContact.predicateForContacts(matchingName: query)
        let contacts = try store.unifiedContacts(matching: predicate, keysToFetch: keys)
        return contacts.map {
            ContactRecord(
                id: $0.identifier,
                givenName: $0.givenName,
                familyName: $0.familyName,
                phone: $0.phoneNumbers.first?.value.stringValue
            )
        }
    }
}
