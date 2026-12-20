import SwiftUI
import RootCore

/// The study card body (mockup s2): word, US/UK IPA, morpheme blocks, derivation, mnemonic, academic example.
struct WordCardView: View {
    @EnvironmentObject var model: AppModel
    let word: Word
    var revealed: Bool
    var onFamily: (() -> Void)?
    /// Tapping a prefix / suffix block opens its affix page (nil = blocks are not tappable).
    var onAffix: ((AffixEntry) -> Void)? = nil

    var body: some View {
        VStack(spacing: 12) {
            Text(word.word)
                .font(.system(size: 38, weight: .heavy))
                .foregroundStyle(Theme.ink)
                .padding(.top, 10)
                .accessibilityIdentifier("card.word")
            ipaRow
            if revealed {
                Text("\(word.pos) \(word.meaning)")
                    .font(.system(size: 16, weight: .medium)).foregroundStyle(Theme.ink)
                    .multilineTextAlignment(.center)
                MorphemeBlocks(morphemes: word.morphemes, onAffix: affixTap)
                HStack(spacing: 6) {
                    Text(word.derivation).font(.system(size: 15)).foregroundStyle(Theme.ink)
                    if let root = model.rootsById[word.rootId], let onFamily {
                        Button { onFamily() } label: {
                            Text("同根 \(root.wordIds.count) 词 ›").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        }
                    }
                }
                .multilineTextAlignment(.center)
                mnemonicCard
                exampleCard
            }
        }
        .frame(maxWidth: .infinity)
    }

    private var affixTap: ((Morpheme) -> Void)? {
        guard let onAffix else { return nil }
        return { m in
            if let e = model.affix(for: m) { onAffix(e) }
        }
    }

    private var ipaRow: some View {
        HStack(spacing: 10) {
            ipaButton(.us, word.ipaUS)
            ipaButton(.uk, word.ipaUK)
            if word.accentDiffers {
                Text("英美不同").font(.system(size: 11, weight: .bold)).foregroundStyle(Theme.red)
                    .padding(.horizontal, 6).padding(.vertical, 2)
                    .background(Theme.red.opacity(0.1), in: Capsule())
            }
        }
    }

    private func ipaButton(_ accent: Accent, _ ipa: String) -> some View {
        Button { Speech.shared.speak(word.word, accent: accent) } label: {
            HStack(spacing: 3) {
                Text("\(accent.flag) /\(ipa)/").font(.system(size: 14))
                Image(systemName: "speaker.wave.2.fill").font(.system(size: 11))
            }
            .foregroundStyle(model.accent == accent ? Theme.ink : Theme.sub)
            .padding(.horizontal, 8).padding(.vertical, 4)
            .background(model.accent == accent ? Theme.chip : Color.clear, in: Capsule())
        }
        .accessibilityLabel("\(accent.label)发音")
    }

    private var mnemonicCard: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Text("💡 记巧").font(.system(size: 12, weight: .bold)).foregroundStyle(Theme.coral)
                if word.mnemonic.homophone {
                    Text("谐音 · 仅辅助").font(.system(size: 11)).foregroundStyle(Theme.sub)
                }
            }
            Text(word.mnemonic.text).font(.system(size: 14)).foregroundStyle(Theme.ink).lineSpacing(4)
        }
        .card()
    }

    private var exampleCard: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("📖 托福语境 · \(word.example.subject)").font(.system(size: 12, weight: .bold)).foregroundStyle(Theme.coral)
            Text(highlighted(word.example.en, word.word)).font(.system(size: 14)).foregroundStyle(Theme.ink).lineSpacing(4)
            HStack {
                Text(word.example.zh).font(.system(size: 12.5)).foregroundStyle(Theme.sub)
                Spacer(minLength: 6)
                Button { Speech.shared.speak(word.example.en, accent: model.accent) } label: {
                    Label("听例句", systemImage: "speaker.wave.2").font(.system(size: 12))
                }
                .foregroundStyle(Theme.ink)
            }
        }
        .card()
    }

    private func highlighted(_ sentence: String, _ target: String) -> AttributedString {
        var a = AttributedString(sentence)
        if let r = a.range(of: target, options: .caseInsensitive) {
            a[r].font = .system(size: 14, weight: .bold)
            a[r].foregroundColor = Theme.ink
        }
        return a
    }
}

struct MorphemeBlocks: View {
    let morphemes: [Morpheme]
    var compact = false
    var onAffix: ((Morpheme) -> Void)? = nil

    var body: some View {
        FlowLayout(spacing: 6, lineSpacing: 6) {
            ForEach(Array(morphemes.enumerated()), id: \.offset) { _, m in
                if let onAffix, m.kind == .prefix || m.kind == .suffix {
                    Button { onAffix(m) } label: { block(m) }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("chip.\(m.kind.rawValue).\(m.text)")
                        .accessibilityLabel("\(m.kind == .prefix ? "前缀" : "后缀") \(m.text)，\(m.meaning ?? "")")
                } else {
                    block(m)
                }
            }
        }
        .fixedSize(horizontal: false, vertical: true)
        .accessibilityElement(children: onAffix == nil ? .combine : .contain)
    }

    @ViewBuilder
    private func block(_ m: Morpheme) -> some View {
        if m.kind == .link {
            Text(m.text)
                .font(.system(size: compact ? 14 : 18, weight: .semibold))
                .foregroundStyle(Theme.sub)
                .padding(.horizontal, 2).padding(.vertical, compact ? 4 : 10)
        } else {
            VStack(spacing: 1) {
                Text(m.text).font(.system(size: compact ? 15 : 22, weight: .bold))
                Text(m.meaning ?? "").font(.system(size: compact ? 10 : 12)).lineLimit(1)
            }
            .foregroundStyle(.white)
            .padding(.horizontal, compact ? 8 : 14).padding(.vertical, compact ? 4 : 8)
            .background(Theme.color(for: m.kind), in: RoundedRectangle(cornerRadius: 12, style: .continuous))
        }
    }
}

/// Read-only word sheet (from the root tree or word lists).
struct WordDetailSheet: View {
    @EnvironmentObject var model: AppModel
    let word: Word
    @State private var affix: AffixEntry?

    var body: some View {
        NavigationStack {
            ScrollView {
                WordCardView(word: word, revealed: true, onFamily: nil, onAffix: { affix = $0 }).padding(18)
            }
            .background(Theme.bg)
            .navigationDestination(item: $affix) { AffixDetailView(entry: $0, allowSession: false) }
            .navigationTitle(model.rootsById[word.rootId].map { "词根 \($0.id) · \($0.meaning)" } ?? "")
            .navigationBarTitleDisplayMode(.inline)
        }
        .presentationDetents([.large])
    }
}
