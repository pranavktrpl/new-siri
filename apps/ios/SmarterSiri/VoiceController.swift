import Foundation

protocol VoiceControllerProtocol {
    func startRecording()
    func stopRecording()
}

final class VoiceController: VoiceControllerProtocol {
    private(set) var isRecording = false

    func startRecording() { isRecording = true }
    func stopRecording() { isRecording = false }
}
