import AVFoundation

/// Offline pronunciation with the system voices (en-US / en-GB). No recorded audio is bundled.
@MainActor
final class Speech {
    static let shared = Speech()
    private let synth = AVSpeechSynthesizer()

    func speak(_ text: String, accent: Accent, slow: Bool = false) {
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .spokenAudio, options: [.duckOthers])
        try? AVAudioSession.sharedInstance().setActive(true)
        if synth.isSpeaking { synth.stopSpeaking(at: .immediate) }
        let u = AVSpeechUtterance(string: text)
        u.voice = AVSpeechSynthesisVoice(language: accent.voice)
        u.rate = slow ? 0.38 : 0.47
        synth.speak(u)
    }
}
