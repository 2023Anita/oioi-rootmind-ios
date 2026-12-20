import SwiftUI
import RootCore

struct TodayView: View {
    @EnvironmentObject var model: AppModel
    @State private var session: StudySession?
    @State private var showPlacement = false
    @State private var finale: Paragraph?
    @State private var showRule = false
    @State private var showOrder = false

    var body: some View {
        let _ = model.revision
        let day = model.today
        let decision = day.decision
        let due = model.dueReviewIds().count
        let newLeft = model.remainingNewToday()
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(headerDate).font(.system(size: 13)).foregroundStyle(Theme.sub)
                        Text("今日计划").font(.system(size: 26, weight: .bold)).foregroundStyle(Theme.ink)
                    }
                    if !model.placementDone && model.learnedCount == 0 {
                        Button { showPlacement = true } label: {
                            HStack(alignment: .top) {
                                Text("🎯 先做 5 分钟词汇量测试：估出你已认识的词，自动跳过，直接从你的水平开始")
                                    .font(.system(size: 13)).multilineTextAlignment(.leading)
                                Spacer(minLength: 0)
                                Image(systemName: "chevron.right")
                            }
                            .foregroundStyle(.white).padding(14)
                            .background(Theme.ink, in: RoundedRectangle(cornerRadius: 16))
                        }
                        .accessibilityIdentifier("today.placement")
                    }
                    quotaCard(decision, day: day)
                    startButton(due: due, newLeft: newLeft, day: day)
                    orderRow
                    statsCard(due: due)
                    baselineCard(decision)
                }
                .padding(.horizontal, 18).padding(.vertical, 8)
            }
            .background(Theme.bg)
            .toolbar(.hidden, for: .navigationBar)
        }
        .fullScreenCover(item: $session) { s in StudySessionView(session: s) }
        .sheet(item: $finale) { p in
            NavigationStack {
                CompleteWordsView(paragraph: p, onFinish: { model.markFinaleDone(p.id); finale = nil })
                    .toolbar { ToolbarItem(placement: .cancellationAction) { Button("关闭") { finale = nil } } }
            }
        }
        .sheet(isPresented: $showPlacement) { PlacementTestView() }
        .sheet(isPresented: $showOrder) {
            NavigationStack {
                StudyOrderView()
                    .toolbar { ToolbarItem(placement: .confirmationAction) { Button("完成") { showOrder = false } } }
            }
            .presentationDetents([.medium, .large])
        }
    }

    /// 学习顺序 shortcut, with the root family 按词根 is working through (e.g. spect 3/15).
    private var orderRow: some View {
        Button { showOrder = true } label: {
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text("学习顺序").font(.system(size: 13)).foregroundStyle(Theme.sub)
                    Spacer()
                    Text(model.studyOrderMode.label).font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.coral)
                    Image(systemName: "chevron.right").font(.system(size: 12, weight: .semibold)).foregroundStyle(Theme.faint)
                }
                if let fam = model.currentFamily, let root = model.rootsById[fam.rootId] {
                    HStack(spacing: 8) {
                        Text("🌱 当前词根").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        Text(root.forms.first ?? root.id).font(.system(size: 15, weight: .bold)).foregroundStyle(Theme.ink)
                        Text(root.meaning).font(.system(size: 13)).foregroundStyle(Theme.sub).lineLimit(1)
                        Spacer()
                        Text("\(fam.learned)/\(fam.total)").font(.system(size: 15, weight: .bold, design: .rounded))
                            .foregroundStyle(Theme.ink)
                    }
                    ProgressView(value: Double(fam.learned), total: Double(max(fam.total, 1))).tint(Theme.root)
                }
            }
            .card()
        }
        .buttonStyle(.plain)
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("today.order")
    }

    private func flowText(due: Int, new: Int) -> String {
        var steps: [String] = []
        if due > 0 { steps.append("复习 \(due)") }
        if new > 0 { steps.append("新词 \(new)") }
        steps.append("补全 1 段")
        return steps.joined(separator: " → ")
    }

    private static let headerFormatter: DateFormatter = {
        let f = DateFormatter()
        f.locale = Locale(identifier: "zh_CN")
        f.dateFormat = "M月d日 EEE"
        return f
    }()

    private static let weekdayFormatter: DateFormatter = {
        let f = DateFormatter()
        f.locale = Locale(identifier: "zh_CN")
        f.dateFormat = "EEE"
        return f
    }()

    private var headerDate: String {
        var s = Self.headerFormatter.string(from: model.now)
        if let d = model.daysToExam { s += " · 距考试 \(d) 天" }
        return s
    }

    private func quotaCard(_ d: QuotaDecision, day: DayRecord) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(d.recommended == 0 ? "今天只复习" : "今日推荐新词").font(.system(size: 13)).foregroundStyle(Theme.sub)
            HStack(alignment: .lastTextBaseline, spacing: 10) {
                Text("\(d.recommended)")
                    .font(.system(size: 56, weight: .heavy, design: .rounded))
                    .foregroundStyle(Theme.coral)
                    .accessibilityIdentifier("today.quota")
                Text(badge(d))
                    .font(.system(size: 13, weight: .bold))
                    .foregroundStyle(d.vsBaselinePercent >= 0 ? Theme.deltaFg : Theme.red)
                    .padding(.horizontal, 8).padding(.vertical, 3)
                    .background(d.vsBaselinePercent >= 0 ? Theme.deltaBg : Theme.red.opacity(0.12), in: RoundedRectangle(cornerRadius: 8))
            }
            FlowLayout(spacing: 4, lineSpacing: 4) {
                ForEach(d.chips, id: \.self) { Chip(text: $0) }
            }
            Text(d.summary + "。")
                .font(.system(size: 13, weight: .medium)).foregroundStyle(Theme.ink)
            Button { withAnimation { showRule.toggle() } } label: {
                Label(showRule ? "收起依据" : "为什么是这个数", systemImage: showRule ? "chevron.up" : "info.circle")
                    .font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
            .accessibilityIdentifier("today.rule")
            if showRule {
                Text("系统依据：连续 3 天完成 ≥95% 且首次记住 ≥90% → 加 10%；记住率 80–90% → 保持；完成 <70% 或记住 <80% → 减 15%，先巩固。到期复习超过基线 4 倍时当天只复习。每天最多变 20%，范围 \(d.range.lowerBound)–\(d.range.upperBound)。")
                    .font(.system(size: 11.5)).foregroundStyle(Theme.sub).lineSpacing(2)
            }
            if day.newLearned > 0 {
                Text("今天已学 \(day.newLearned) 个新词 · 复习 \(day.reviewsDone) 次").font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
        }
        .card()
    }

    private func badge(_ d: QuotaDecision) -> String {
        let p = d.vsBaselinePercent
        let arrow = p > 0 ? "↑" : (p < 0 ? "↓" : "")
        return p == 0 ? "基线 \(model.baseline)" : "基线 \(model.baseline) · \(arrow)\(abs(p))%"
    }

    private func baselineCard(_ d: QuotaDecision) -> some View {
        VStack(spacing: 6) {
            HStack {
                Text("我的基线").font(.system(size: 14, weight: .bold))
                Spacer()
                Text("\(model.baseline) 个 / 天").font(.system(size: 14, weight: .bold))
            }
            Slider(value: Binding(get: { Double(model.baseline) },
                                  set: { model.baseline = Int(($0 / 5).rounded() * 5) }),
                   in: 10...100, step: 5)
                .tint(Theme.ink)
                .accessibilityIdentifier("today.baseline")
            HStack {
                Text("10"); Spacer(); Text("动态范围 \(d.range.lowerBound)–\(d.range.upperBound)"); Spacer(); Text("100")
            }
            .font(.system(size: 11)).foregroundStyle(Theme.faint)
        }
        .foregroundStyle(Theme.ink)
        .card()
    }

    /// The old 曲线 tab, folded into one card: streak, mastered, learned, and the 7-day due forecast.
    private func statsCard(due: Int) -> some View {
        let forecast = model.forecast(days: 7)
        let maxV = max(forecast.max() ?? 1, 1)
        return VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 0) {
                stat("🔥 连续", "\(model.streak)", "天", id: "stats.streak")
                stat("熟练掌握", "\(model.masteredCount)", "词", id: "stats.mastered")
                stat("已学", "\(model.learnedCount)", "/ \(model.totalWordCount)", id: "stats.learned")
            }
            Divider()
            HStack {
                Text("未来 7 天到期复习").font(.system(size: 13, weight: .bold))
                Spacer()
                Text("今天 \(due) · 约 \(model.estimatedMinutes(reviews: due, new: 0)) 分钟").font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
            HStack(alignment: .bottom, spacing: 10) {
                ForEach(Array(forecast.enumerated()), id: \.offset) { i, n in
                    VStack(spacing: 3) {
                        Text("\(n)").font(.system(size: 10, weight: .semibold)).foregroundStyle(Theme.sub)
                        RoundedRectangle(cornerRadius: 4)
                            .fill(i == 0 ? Theme.coral : Theme.ink.opacity(0.85))
                            .frame(height: n == 0 ? 2 : max(CGFloat(n) / CGFloat(maxV) * 44, 4))
                        Text(dayLabel(i)).font(.system(size: 10)).foregroundStyle(Theme.faint)
                    }
                    .frame(maxWidth: .infinity)
                }
            }
            .frame(height: 76, alignment: .bottom)
            if model.averageRecall != nil, model.forgettingIfSkipped > 0 {
                Text("今天不复习，明天预计会忘掉约 \(model.forgettingIfSkipped) 个词").font(.system(size: 12)).foregroundStyle(Theme.red)
            }
        }
        .foregroundStyle(Theme.ink)
        .card()
    }

    private func stat(_ title: String, _ value: String, _ unit: String, id: String) -> some View {
        VStack(alignment: .leading, spacing: 1) {
            Text(title).font(.system(size: 12)).foregroundStyle(Theme.sub)
            HStack(alignment: .lastTextBaseline, spacing: 3) {
                Text(value).font(.system(size: 24, weight: .semibold, design: .rounded)).foregroundStyle(Theme.ink)
                    .accessibilityIdentifier(id)
                Text(unit).font(.system(size: 11)).foregroundStyle(Theme.sub)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private func dayLabel(_ i: Int) -> String {
        if i == 0 { return "今天" }
        if i == 1 { return "明天" }
        return Self.weekdayFormatter.string(from: model.now.addingTimeInterval(Double(i) * 86400))
    }

    @ViewBuilder
    private func startButton(due: Int, newLeft: Int, day: DayRecord) -> some View {
        let available = model.newWordIds(count: newLeft).count
        if due + available > 0 {
            VStack(spacing: 6) {
                Button("开始今天 · 约 \(model.estimatedMinutes(reviews: due, new: available) + 2) 分钟") {
                    session = StudySession(model: model, kind: .today)
                }
                .buttonStyle(PrimaryButtonStyle())
                .accessibilityIdentifier("today.start")
                Text(flowText(due: due, new: available))
                    .font(.system(size: 12)).foregroundStyle(Theme.sub)
                    .accessibilityIdentifier("today.flow")
            }
        } else {
            VStack(spacing: 8) {
                Text("今天的任务完成了 🎉").font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                if !model.finaleDoneToday, day.newLearned + day.reviewsDone > 0,
                   let p = model.finaleParagraph(sessionWords: model.todayWords()) {
                    Button("补全 1 段收尾 · Complete the Words") { finale = p }
                        .buttonStyle(PrimaryButtonStyle())
                        .accessibilityIdentifier("today.finale")
                }
                Button("再学 5 个新词") { session = StudySession(model: model, kind: .extraNew(5)) }
                    .buttonStyle(PrimaryButtonStyle(color: Theme.ink))
                    .disabled(model.newWordIds(count: 1).isEmpty)
            }
            .frame(maxWidth: .infinity)
        }
    }
}
