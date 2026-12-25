import SwiftUI
import RootCore

/// The study card body (mockup s2): word, US/UK IPA, morpheme blocks, derivation, mnemonic, academic example.
/// 先猜后揭: face down, a new word shows only its blocks (guess the meaning from the parts) and a review only the word;
/// the blocks stay where they are when the card is revealed, and the answer appears beneath them.
struct WordCardView: View {
    @EnvironmentObject var model: AppModel
    let word: Word
    var revealed: Bool
    /// Face-down new words show their morpheme blocks as the clue.
    var isNew: Bool = false
    var onFamily: (() -> Void)?
    /// Tapping a prefix / suffix block opens its affix page (nil = blocks are not tappable).
    var onAffix: ((AffixEntry) -> Void)? = nil
    /// The in-bank 易混词 partner whose card is open.
    @State private var partner: Word?

    var body: some View {
        VStack(spacing: 12) {
            Text(word.word)
                .font(.system(size: 38, weight: .heavy))
                .foregroundStyle(Theme.ink)
                .padding(.top, 10)
                .accessibilityIdentifier("card.word")
            ipaRow
            if (revealed || isNew) && !word.isLoose {
                MorphemeBlocks(morphemes: word.morphemes, onAffix: revealed ? affixTap : nil)
                    .padding(.top, 4)
            }
            if revealed && word.isLoose {
                // No genuine root split: say so instead of forcing fake blocks.
                Text("🧩 无可靠词根 · 靠搭配和语境记")
                    .font(.system(size: 12, weight: .semibold)).foregroundStyle(Theme.sub)
                    .padding(.horizontal, 10).padding(.vertical, 5)
                    .background(Theme.chip, in: Capsule())
                    .padding(.top, 4)
                    .accessibilityIdentifier("card.noRoot")
            }
            if revealed { pictureSection }
            if !revealed && isNew {
                VStack(spacing: 6) {
                    if word.isLoose {
                        // No reliable root split: the clue is the sentence it lives in.
                        Text("🤔 读例句，从语境猜它的意思").font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                        Text(highlighted(word.example.en, word.word))
                            .font(.system(size: 14)).foregroundStyle(Theme.ink).multilineTextAlignment(.center).lineSpacing(3)
                    } else {
                        Text("🤔 看积木，先猜它的意思").font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                        Text("把每块的意思连起来说一遍，想好了再揭晓。先猜再看，记得更牢。")
                            .font(.system(size: 13)).foregroundStyle(Theme.sub).multilineTextAlignment(.center)
                    }
                }
                .padding(.vertical, 14).padding(.horizontal, 16)
                .frame(maxWidth: .infinity)
                .background(Theme.chip, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
                .padding(.top, 8)
                .accessibilityElement(children: .combine)
                .accessibilityIdentifier("card.guessHint")
            }
            if revealed {
                Text("\(word.pos) \(word.meaning)")
                    .font(.system(size: 18, weight: .semibold)).foregroundStyle(Theme.ink)
                    .multilineTextAlignment(.center)
                    .accessibilityIdentifier("card.meaning")
                if !word.derivation.isEmpty || model.rootsById[word.rootId] != nil {
                HStack(spacing: 6) {
                    Text(word.derivation).font(.system(size: 15)).foregroundStyle(Theme.ink)
                    if let root = model.rootsById[word.rootId], let onFamily {
                        Button { onFamily() } label: {
                            Text("同根 \(root.wordIds.count) 词 ›").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        }
                    }
                }
                .multilineTextAlignment(.center)
                }
                mnemonicCard
                exampleCard
                let groups = model.confusables.groups(for: word.id)
                if !groups.isEmpty { confusablesCard(groups) }
            }
        }
        .frame(maxWidth: .infinity)
        .sheet(item: $partner) { WordDetailSheet(word: $0) }
    }

    /// 易混词: each group's 口诀, then this word and its partners with the 区分点 (and a short example when there is one).
    /// In-bank partners open their card; outside partners (not in the bank) are plain text.
    private func confusablesCard(_ groups: [ConfusableGroup]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("⚖️ 易混词").font(.system(size: 12, weight: .bold)).foregroundStyle(Theme.coral)
                .accessibilityIdentifier("card.confusables")
            ForEach(Array(groups.enumerated()), id: \.element.id) { i, g in
                if i > 0 { Divider() }
                VStack(alignment: .leading, spacing: 5) {
                    Text(g.mnemonic).font(.system(size: 13.5, weight: .semibold)).foregroundStyle(Theme.ink)
                        .fixedSize(horizontal: false, vertical: true)
                    ForEach(g.ordered(for: word.id), id: \.word) { w in confusableRow(w) }
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .card()
    }

    private func confusableRow(_ w: ConfusableWord) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack(alignment: .firstTextBaseline, spacing: 8) {
                Group {
                    if w.word == word.id {
                        Text(w.word).font(.system(size: 14, weight: .bold)).foregroundStyle(Theme.ink)
                    } else if w.inBank, let target = model.wordsById[w.word] {
                        Button { partner = target } label: {
                            Text("\(w.word) ›").font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.coral)
                        }
                        .buttonStyle(.plain)
                        .accessibilityIdentifier("confusable.\(w.word)")
                        .accessibilityLabel("易混词 \(w.word)，打开词卡")
                    } else {
                        Text(w.word).font(.system(size: 14)).foregroundStyle(Theme.sub)
                            .accessibilityIdentifier("confusable.outside.\(w.word)")
                    }
                }
                .lineLimit(1).minimumScaleFactor(0.75)
                .frame(width: 96, alignment: .leading)
                Text(w.note).font(.system(size: 13)).foregroundStyle(Theme.ink)
                    .fixedSize(horizontal: false, vertical: true)
            }
            if let ex = w.example {
                Text(ex).font(.system(size: 12).italic()).foregroundStyle(Theme.sub)
                    .padding(.leading, 104)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }

    /// 画面记忆 (1.0.2, card mock v2): the word's own picture, else its main root picture (rootless words without a
    /// word picture show none), then the red 画面链 line when the words manifest has one. Shown on the revealed side only,
    /// so the face-down card still asks for a guess from the blocks.
    @ViewBuilder
    private var pictureSection: some View {
        let pics = PictureLibrary.shared
        if let pic = pics.cardPicture(for: word) {
            PictureView(file: pic.file, idea: pic.idea)
                .padding(.top, 6)
                .accessibilityIdentifier("card.picture")
        }
        if let chain = pics.chain(for: word.id) {
            Text(chain)
                .font(.system(size: 16, weight: .bold)).foregroundStyle(Color(hex: 0xE85A3C))  // picture vermilion
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
                .padding(.top, 2)
                .accessibilityIdentifier("card.chain")
        }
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
        .frame(maxWidth: .infinity, alignment: .leading)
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
