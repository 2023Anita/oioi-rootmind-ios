import SwiftUI
import RootCore

struct SettingsView: View {
    @EnvironmentObject var model: AppModel
    @State private var confirmReset = false
    @State private var showPlacement = false

    var body: some View {
        let range = QuotaEngine.range(baseline: model.baseline)
        NavigationStack {
            Form {
                Section("词库") {
                    NavigationLink("选择词库（已选 \(model.selectedWordCount) 词）") { WordBankView() }
                        .accessibilityIdentifier("settings.wordbank")
                    Button("5 分钟词汇量测试") { showPlacement = true }
                    NavigationLink { StudyOrderView() } label: {
                        HStack {
                            Text("学习顺序")
                            Spacer()
                            Text(model.studyOrderMode.label).foregroundStyle(Theme.sub)
                        }
                    }
                    .accessibilityIdentifier("settings.order")
                }
                Section {
                    Toggle(isOn: $model.spicyMnemonics) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text("🌶 辣味记巧")
                            Text("成人向搞笑记忆，18+").font(.caption).foregroundStyle(Theme.sub)
                        }
                    }
                    .tint(Theme.coral)
                    .accessibilityIdentifier("settings.spicy")
                } header: {
                    Text("记巧")
                } footer: {
                    Text("打开后，有辣味记巧的词会在正常记巧下面多显示一条。默认关闭。")
                }
                Section("学习计划") {
                    Stepper(value: $model.baseline, in: 10...100, step: 5) {
                        VStack(alignment: .leading) {
                            Text("每日新词基线：\(model.baseline) 个")
                            Text("App 每天在 \(range.lowerBound)–\(range.upperBound) 之间动态推荐").font(.caption).foregroundStyle(Theme.sub)
                        }
                    }
                    .accessibilityIdentifier("settings.baseline")
                    Toggle("设置考试日期", isOn: Binding(get: { model.examDate != nil },
                                                    set: { on in
                                                        guard on != (model.examDate != nil) else { return }
                                                        model.examDate = on ? Calendar.current.date(byAdding: .day, value: 90, to: Date()) : nil
                                                    }))
                    if let exam = model.examDate {
                        // Fixed lower bound (start of today) and no-op writes ignored: a `Date()...` range is new on every
                        // render, and a picker echoing its value back into a @Published property re-renders the whole app.
                        DatePicker("考试日期",
                                   selection: Binding(get: { exam }, set: { d in
                                       guard let old = model.examDate, !Calendar.current.isDate(old, inSameDayAs: d) else { return }
                                       model.examDate = d
                                   }),
                                   in: Calendar.current.startOfDay(for: model.now)...,
                                   displayedComponents: .date)
                            .environment(\.locale, Locale(identifier: "zh_CN"))
                    }
                    VStack(alignment: .leading) {
                        Text("目标记住率：\(Int((model.targetRetention * 100).rounded()))%")
                        Slider(value: Binding(get: { model.targetRetention }, set: { v in
                            let r = (v * 100).rounded() / 100
                            if abs(r - model.targetRetention) > 0.001 { model.targetRetention = r }
                        }), in: 0.85...0.95, step: 0.01)
                        Text("越高复习越频繁；默认 90%").font(.caption).foregroundStyle(Theme.sub)
                    }
                    Toggle("周日只复习（不学新词）", isOn: $model.sundayReviewOnly)
                }
                Section("发音") {
                    Picker("默认口音", selection: $model.accent) {
                        ForEach(Accent.allCases) { Text("\($0.flag) \($0.label)").tag($0) }
                    }
                    .pickerStyle(.segmented)
                    Button("试听 schedule") { Speech.shared.speak("schedule", accent: model.accent) }
                    Text("发音来自 iOS 离线语音；可在 设置 › 辅助功能 › 朗读内容 › 声音 里下载增强版英语语音。")
                        .font(.caption).foregroundStyle(Theme.sub)
                }
                Section("数据") {
                    Text("所有学习记录只存在这台 iPhone 上：无账号、不联网、不追踪。").font(.caption).foregroundStyle(Theme.sub)
                    Button("重置学习数据", role: .destructive) { confirmReset = true }
                }
                Section("关于") {
                    NavigationLink("致谢与许可") { CreditsView() }
                    Text("本 App 与 ETS 无关联，未经 ETS 认可。TOEFL® 是 ETS 的注册商标。\nNot affiliated with or endorsed by ETS. TOEFL is a registered trademark of ETS.")
                        .font(.caption).foregroundStyle(Theme.sub)
                    HStack {
                        Text("版本")
                        Spacer()
                        Text("\(Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "") (\(Bundle.main.object(forInfoDictionaryKey: "CFBundleVersion") as? String ?? "")) · 词库 \(model.content.contentVersion)")
                            .foregroundStyle(Theme.sub)
                    }
                }
            }
            .navigationTitle("我的")
            .confirmationDialog("清空全部学习记录和设置？此操作不能撤销。", isPresented: $confirmReset, titleVisibility: .visible) {
                Button("重置", role: .destructive) { model.resetAll() }
            }
            .sheet(isPresented: $showPlacement) { PlacementTestView() }
        }
    }
}

/// Word bank selection (mockup s5).
struct WordBankView: View {
    @EnvironmentObject var model: AppModel
    @State private var showPlacement = false

    var body: some View {
        let selected = model.selectedWordCount
        let daily = max(model.today.standing, 1)
        ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                VStack(alignment: .leading, spacing: 6) {
                    HStack(alignment: .lastTextBaseline, spacing: 4) {
                        Text("已收录").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        Text(model.totalWordCount.formatted()).font(.system(size: 26, weight: .heavy, design: .rounded)).foregroundStyle(Theme.ink)
                            .accessibilityIdentifier("bank.collected")
                        Text("/ 目标 \(model.targetWordCount.formatted()) 词").font(.system(size: 13)).foregroundStyle(Theme.sub)
                    }
                    ProgressView(value: Double(min(model.totalWordCount, model.targetWordCount)), total: Double(max(model.targetWordCount, 1)))
                        .tint(Theme.coral)
                    Text("词库持续扩充中，新词随更新自动加入。已选 \(selected) 词 · 按每天约 \(daily) 个，约 \(Int((Double(model.remainingNewCount) / Double(daily)).rounded(.up))) 天学完已收录部分。")
                        .font(.system(size: 12)).foregroundStyle(Theme.sub)
                }
                .card()
                Button { showPlacement = true } label: {
                    Text("🎯 先做 5 分钟词汇量测试：估出你已认识的词，自动跳过、直接从你的水平开始")
                        .font(.system(size: 13)).multilineTextAlignment(.leading)
                        .foregroundStyle(.white).padding(14)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(Theme.ink, in: RoundedRectangle(cornerRadius: 16))
                }
                ForEach(model.content.tiers, id: \.level) { tier in
                    tierRow(tier)
                }
                let packs = model.content.packs.filter(\.available)
                if !packs.isEmpty {
                    // Subjects are only a filter tag on words; shown once any pack has words.
                    Text("学科标签").font(.system(size: 14, weight: .bold)).foregroundStyle(Theme.ink).padding(.top, 8)
                    FlowLayout(spacing: 6, lineSpacing: 6) {
                        ForEach(packs) { p in
                            Text("\(p.emoji) \(p.name)").font(.system(size: 12.5))
                                .padding(.horizontal, 10).padding(.vertical, 6)
                                .background(Color.white, in: Capsule())
                                .foregroundStyle(Theme.ink)
                        }
                    }
                }
                Text("词频分级依据 ECDICT 词频（COCA/BNC 排名）：前 2000 → L1，2001–3500 → L2，3501–5500 → L3，其余 → L4。")
                    .font(.system(size: 11)).foregroundStyle(Theme.faint)
            }
            .padding(.horizontal, 18).padding(.bottom, 16)
        }
        .background(Theme.bg)
        .navigationTitle("选择词库")
        .sheet(isPresented: $showPlacement) { PlacementTestView() }
    }

    private func tierRow(_ t: Tier) -> some View {
        let p = model.tierProgress(t)
        let lower = (model.content.tiers.filter { $0.level < t.level }.map(\.cumulative).max() ?? 0) + 1
        let on = model.selectedTiers.contains(t.level)
        return Button {
            var s = model.selectedTiers
            if on { if s.count > 1 { s.remove(t.level) } } else { s.insert(t.level) }
            model.selectedTiers = s
        } label: {
            HStack(spacing: 12) {
                Text("L\(t.level)").font(.system(size: 15, weight: .heavy)).foregroundStyle(.white)
                    .frame(width: 44, height: 44).background(Theme.tierColor(t.level), in: RoundedRectangle(cornerRadius: 12))
                VStack(alignment: .leading, spacing: 2) {
                    Text("\(t.name)\(t.level == 2 ? " · 必背" : "")").font(.system(size: 15, weight: .bold))
                    Text("词频 \(lower.formatted())–\(t.cumulative.formatted()) · \(t.note)").font(.system(size: 11.5)).foregroundStyle(Theme.sub)
                    HStack(spacing: 6) {
                        ProgressView(value: Double(min(p.collected, p.target)), total: Double(max(p.target, 1)))
                            .tint(Theme.tierColor(t.level)).frame(width: 64)
                        Text("已收录 \(p.collected.formatted()) / 目标 \(p.target.formatted())").font(.system(size: 11)).foregroundStyle(Theme.sub)
                            .accessibilityIdentifier("tier.\(t.level).progress")
                    }
                }
                Spacer()
                Image(systemName: on ? "checkmark.circle.fill" : "circle")
                    .font(.system(size: 22)).foregroundStyle(on ? Theme.coral : Color(hex: 0xC3C8D3))
            }
            .foregroundStyle(Theme.ink)
            .multilineTextAlignment(.leading)
            .padding(12)
            .background(Color.white, in: RoundedRectangle(cornerRadius: 16))
            .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(t.level == 2 && on ? Theme.coral : Color.clear, lineWidth: 2))
        }
        .accessibilityIdentifier("tier.\(t.level)")
    }
}

/// 5-minute placement test: 认识 / 不认识 on a spread of words; known words are skipped as new and count as mastered.
struct PlacementTestView: View {
    @EnvironmentObject var model: AppModel
    @Environment(\.dismiss) private var dismiss
    @State private var words: [Word] = []
    @State private var index = 0
    @State private var known: [String] = []
    @State private var started: Date?
    @State private var done = false

    var body: some View {
        NavigationStack {
            VStack(spacing: 16) {
                if started == nil {
                    intro
                } else if done || index >= words.count {
                    result
                } else {
                    question(words[index])
                }
            }
            .padding(20)
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(Theme.bg)
            .navigationTitle("词汇量测试")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) { Button("关闭") { dismiss() } } }
        }
    }

    private var intro: some View {
        VStack(spacing: 14) {
            Spacer()
            Text("🎯").font(.system(size: 50))
            Text("5 分钟估出你认识哪些词").font(.system(size: 20, weight: .bold)).foregroundStyle(Theme.ink)
            Text("会出现 40 个词。只要你确定知道中文意思就点「认识」，拿不准就点「不认识」。认识的词会跳过新学，直接算作熟练。")
                .font(.system(size: 14)).foregroundStyle(Theme.sub).multilineTextAlignment(.center)
            Spacer()
            Button("开始") {
                words = sample()
                started = Date()
            }
            .buttonStyle(PrimaryButtonStyle())
            .accessibilityIdentifier("placement.start")
        }
    }

    private func question(_ w: Word) -> some View {
        VStack(spacing: 16) {
            TimelineView(.periodic(from: started ?? Date(), by: 1)) { ctx in
                let left = max(300 - Int(ctx.date.timeIntervalSince(started ?? ctx.date)), 0)
                Text("\(index + 1) / \(words.count) · 剩 \(left / 60):\(String(format: "%02d", left % 60))")
                    .font(.system(size: 13)).foregroundStyle(Theme.sub)
                    .onChange(of: left) { _, v in if v == 0 { done = true } }
            }
            Spacer()
            Text(w.word).font(.system(size: 40, weight: .heavy)).foregroundStyle(Theme.ink)
            Button { Speech.shared.speak(w.word, accent: model.accent) } label: {
                Label("/\(model.accent == .us ? w.ipaUS : w.ipaUK)/", systemImage: "speaker.wave.2.fill")
            }
            .foregroundStyle(Theme.sub)
            Spacer()
            HStack(spacing: 12) {
                Button("不认识") { index += 1 }.buttonStyle(PrimaryButtonStyle(color: Theme.faint))
                    .accessibilityIdentifier("placement.no")
                Button("认识") { known.append(w.id); index += 1 }.buttonStyle(PrimaryButtonStyle(color: Theme.green))
                    .accessibilityIdentifier("placement.yes")
            }
        }
    }

    private var result: some View {
        let seen = max(min(index, words.count), 1)
        let pct = Int((Double(known.count) / Double(seen) * 100).rounded())
        return VStack(spacing: 14) {
            Spacer()
            Text("认识 \(known.count) / \(seen)").font(.system(size: 24, weight: .bold)).foregroundStyle(Theme.ink)
            Text("约占已收录词库的 \(pct)%，相当于你已认识约 \(pct * model.totalWordCount / 100) 个词。")
                .font(.system(size: 14)).foregroundStyle(Theme.sub).multilineTextAlignment(.center)
            Spacer()
            Button(known.isEmpty ? "完成" : "把 \(known.count) 个认识的词标为熟练，跳过新学") {
                model.markKnown(known)
                dismiss()
            }
            .buttonStyle(PrimaryButtonStyle())
            .accessibilityIdentifier("placement.apply")
        }
    }

    /// 40 words spread over tiers (more from the frequent tiers), each from a different root where possible.
    private func sample() -> [Word] {
        var rng = SystemRandomNumberGenerator()
        let quota = [1: 14, 2: 10, 3: 8, 4: 8]
        var out: [Word] = []
        for (tier, n) in quota.sorted(by: { $0.key < $1.key }) {
            let pool = model.studyOrder.filter { $0.tier == tier && model.mastery($0.id) == .unlearned }.shuffled(using: &rng)
            out += pool.prefix(n)
        }
        return out.shuffled(using: &rng)
    }
}

struct CreditsView: View {
    @EnvironmentObject var model: AppModel

    var body: some View {
        List {
            Section("数据与算法") {
                ForEach(model.content.credits, id: \.name) { c in
                    VStack(alignment: .leading, spacing: 3) {
                        Text(c.name).font(.system(size: 15, weight: .semibold))
                        Text("\(c.author) · \(c.license)").font(.caption).foregroundStyle(Theme.sub)
                        Text(c.use).font(.caption)
                        Text(c.url).font(.caption2).foregroundStyle(Theme.faint).textSelection(.enabled)
                    }
                    .padding(.vertical, 2)
                }
            }
            Section("内容说明") {
                Text("词根拆分、记巧、例句和补全短文都由 OiOi 原创（AI 辅助起草、人工审校），没有使用任何商业词书（如红宝书、绿宝书）的词表、记巧或例句。没有可靠词源的词不硬拆。")
                Text("标「谐音 · 仅辅助」的记巧只帮你起个头，请以真人/系统发音为准。")
                Text("发音使用 iOS 自带的离线语音；音标来自上面列出的开源发音词典，部分经人工校对。")
            }
            Section("许可") {
                Text("App 源代码：MIT License（github.com/2023Anita/oioi-rootmind-ios）。")
                Text("OiOi 名称、标志、App 图标与美术素材 © Lixin Yin / OiOi Academy，保留所有权利。")
            }
            Section("商标") {
                Text("本 App 与 ETS 无关联，未经 ETS 认可或审核。TOEFL® 与 TOEFL iBT® 是 ETS 的注册商标。")
                Text("Not affiliated with or endorsed by ETS. TOEFL and TOEFL iBT are registered trademarks of ETS.")
            }
        }
        .font(.system(size: 13))
        .navigationTitle("致谢与许可")
    }
}

/// 学习顺序: 按词根 (default) / 按级别 / 乱序. Reached from 我的 and from Today's 学习顺序 row.
struct StudyOrderView: View {
    @EnvironmentObject var model: AppModel

    var body: some View {
        List {
            Section {
                ForEach(StudyOrderMode.allCases) { mode in
                    Button {
                        if model.studyOrderMode != mode { model.studyOrderMode = mode }
                    } label: {
                        HStack(alignment: .top, spacing: 10) {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(mode.label + (mode == .byRoot ? "（默认）" : ""))
                                    .font(.system(size: 16, weight: .semibold)).foregroundStyle(Theme.ink)
                                Text(mode.detail).font(.system(size: 13)).foregroundStyle(Theme.sub)
                            }
                            Spacer()
                            if model.studyOrderMode == mode {
                                Image(systemName: "checkmark").font(.system(size: 15, weight: .bold)).foregroundStyle(Theme.coral)
                            }
                        }
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityAddTraits(model.studyOrderMode == mode ? .isSelected : [])
                    .accessibilityIdentifier("order.\(mode.rawValue)")
                }
            } footer: {
                Text("只影响新词的顺序；复习永远按记忆曲线安排。只在已选级别里出词。")
            }
            if model.studyOrderMode == .byRoot, let fam = model.currentFamily, let root = model.rootsById[fam.rootId] {
                Section("当前词根") {
                    HStack {
                        Text(root.forms.first ?? root.id).font(.system(size: 16, weight: .bold))
                        Text(root.meaning).foregroundStyle(Theme.sub)
                        Spacer()
                        Text("\(fam.learned)/\(fam.total)").font(.system(size: 15, weight: .bold, design: .rounded))
                    }
                    Text("想换词根：在「词根」里打开任意词根，点「从这个根开始背」。").font(.caption).foregroundStyle(Theme.sub)
                }
            }
        }
        .navigationTitle("学习顺序")
        .navigationBarTitleDisplayMode(.inline)
    }
}
