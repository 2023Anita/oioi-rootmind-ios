import SwiftUI
import RootCore

struct StudySessionView: View {
    @EnvironmentObject var model: AppModel
    @ObservedObject var session: StudySession
    @Environment(\.dismiss) private var dismiss
    @State private var familyRoot: Root?
    @State private var affix: AffixEntry?
    @State private var finale: Paragraph?

    var body: some View {
        NavigationStack {
            content
                .toolbar(.hidden, for: .navigationBar)
                .navigationDestination(item: $finale) { p in
                    CompleteWordsView(paragraph: p, onFinish: {
                        model.markFinaleDone(p.id)
                        dismiss()
                    })
                }
        }
    }

    private var content: some View {
        VStack(spacing: 0) {
            header
            if let item = session.current, let word = model.wordsById[item.wordId] {
                ScrollView {
                    VStack(spacing: 12) {
                        if let from = item.linkedFrom {
                            Chip(text: "🔗 同族联动：刚才忘了 \(from)，顺带复习同根词")
                        } else if item.retry {
                            Chip(text: "↻ 再来一遍")
                        } else if item.isNew {
                            Chip(text: "🌱 新词")
                        }
                        WordCardView(word: word, revealed: session.revealed, isNew: item.isNew,
                                     onFamily: { familyRoot = model.rootsById[word.rootId] },
                                     onAffix: { affix = $0 })
                    }
                    .padding(.horizontal, 18).padding(.bottom, 20)
                }
                .id(session.index)
                footer(for: item)
            } else {
                finished
            }
        }
        .background(Theme.bg.ignoresSafeArea())
        .sheet(item: $familyRoot) { root in
            NavigationStack { RootTreeView(root: root, allowSession: false) }
        }
        .sheet(item: $affix) { entry in
            // Small sheet: meaning, part of speech (suffixes) and the same-affix words; drag up for the full list.
            NavigationStack { AffixDetailView(entry: entry, allowSession: false) }
                .presentationDetents([.medium, .large])
        }
        .onAppear(perform: autoSpeak)
        .onChange(of: session.index) { _, _ in autoSpeak() }
    }

    private func autoSpeak() {
        guard let item = session.current, item.isNew, let w = model.wordsById[item.wordId] else { return }
        Speech.shared.speak(w.word, accent: model.accent)
    }

    private var header: some View {
        VStack(spacing: 8) {
            HStack {
                Button { dismiss() } label: { Image(systemName: "xmark").font(.system(size: 16, weight: .semibold)) }
                    .foregroundStyle(Theme.ink)
                    .accessibilityIdentifier("session.close")
                Spacer()
                Text(progressText).font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.ink)
            }
            GeometryReader { g in
                ZStack(alignment: .leading) {
                    Capsule().fill(Theme.line)
                    Capsule().fill(Theme.coral).frame(width: g.size.width * progress)
                }
            }
            .frame(height: 6)
        }
        .padding(.horizontal, 18).padding(.top, 8).padding(.bottom, 4)
    }

    private var progress: CGFloat {
        let total = session.queue.count
        return total == 0 ? 1 : CGFloat(session.index) / CGFloat(total)
    }

    private var progressText: String {
        if session.plannedNew > 0 {
            return "新词 \(session.newDone) / \(session.plannedNew) · 剩 \(session.remaining)"
        }
        return "复习 · 剩 \(session.remaining)"
    }

    @ViewBuilder
    private func footer(for item: StudySession.Item) -> some View {
        if session.revealed {
            let labels = model.previews(for: item.wordId)
            HStack(spacing: 8) {
                ForEach(Rating.allCases, id: \.self) { r in
                    Button { withAnimation(.easeOut(duration: 0.15)) { session.answer(r) } } label: {
                        VStack(spacing: 2) {
                            Text(r.label).font(.system(size: 14, weight: .bold))
                            Text(labels[r] ?? "").font(.system(size: 10))
                        }
                        .foregroundStyle(.white)
                        .frame(maxWidth: .infinity).padding(.vertical, 9)
                        .background(Theme.gradeColor(r), in: RoundedRectangle(cornerRadius: 12))
                    }
                    .accessibilityIdentifier("grade.\(r.rawValue)")
                }
            }
            .padding(.horizontal, 18).padding(.vertical, 10)
            .background(Theme.bg)
        } else {
            Button(item.isNew ? "想好了，揭晓" : "显示答案") { withAnimation { session.revealed = true } }
                .buttonStyle(PrimaryButtonStyle(color: Theme.ink))
                .padding(.horizontal, 18).padding(.vertical, 10)
                .accessibilityIdentifier("session.reveal")
        }
    }

    private var finished: some View {
        VStack(spacing: 14) {
            Spacer()
            Text("🎉").font(.system(size: 56))
            Text("这一轮完成了").font(.system(size: 22, weight: .bold)).foregroundStyle(Theme.ink)
            Text("回答 \(session.answered) 次 · 新学 \(session.newDone) 个 · 记得/秒杀 \(session.good) 次")
                .font(.system(size: 14)).foregroundStyle(Theme.sub)
            let d = model.today.decision
            Text("今日推荐 \(d.recommended) 个，已学 \(model.today.newLearned) 个").font(.system(size: 13)).foregroundStyle(Theme.sub)
            Spacer()
            if let p = finaleCandidate {
                VStack(alignment: .leading, spacing: 6) {
                    Text("最后一步 · Complete the Words").font(.system(size: 15, weight: .bold)).foregroundStyle(Theme.ink)
                    let hits = Set(p.targetWordIds).intersection(session.studiedWords).count
                    Text(hits > 0 ? "用刚学的 \(hits) 个词补全一段「\(p.title)」，约 2 分钟。"
                                  : "补全一段「\(p.title)」，约 2 分钟，练练拼写和语境。")
                        .font(.system(size: 13)).foregroundStyle(Theme.sub)
                }
                .card()
                .padding(.horizontal, 18)
                Button("补全 1 段，收尾") { finale = p }
                    .buttonStyle(PrimaryButtonStyle())
                    .padding(.horizontal, 18)
                    .accessibilityIdentifier("session.finale")
                Button("今天先到这") { dismiss() }
                    .font(.system(size: 15)).foregroundStyle(Theme.sub)
                    .padding(.bottom, 18)
                    .accessibilityIdentifier("session.done")
            } else {
                Button("完成") { dismiss() }.buttonStyle(PrimaryButtonStyle()).padding(18)
                    .accessibilityIdentifier("session.done")
            }
        }
    }

    /// Today's session closes with one Complete-the-Words paragraph (once per day).
    private var finaleCandidate: Paragraph? {
        guard session.isToday, session.answered > 0, !model.finaleDoneToday else { return nil }
        return model.finaleParagraph(sessionWords: session.studiedWords)
    }
}
