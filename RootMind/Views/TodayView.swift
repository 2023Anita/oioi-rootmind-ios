import SwiftUI
import RootCore

struct TodayView: View {
    @EnvironmentObject var model: AppModel
    @State private var session: StudySession?
    @State private var showPlacement = false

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
                    startButton(due: due, newLeft: newLeft)
                    HStack(spacing: 10) {
                        mini(title: "到期复习", value: "\(due)", foot: "约 \(model.estimatedMinutes(reviews: due, new: 0)) 分钟")
                        mini(title: "熟练掌握", value: "\(model.masteredCount)", foot: "/ 本版 \(model.content.words.count) 词")
                    }
                    baselineCard(decision)
                    weekCard(today: day)
                }
                .padding(.horizontal, 18).padding(.vertical, 8)
            }
            .background(Theme.bg)
            .toolbar(.hidden, for: .navigationBar)
        }
        .fullScreenCover(item: $session) { s in StudySessionView(session: s) }
        .sheet(isPresented: $showPlacement) { PlacementTestView() }
    }

    private var headerDate: String {
        let f = DateFormatter()
        f.locale = Locale(identifier: "zh_CN")
        f.dateFormat = "M月d日 EEE"
        var s = f.string(from: model.now)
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
            Text("系统依据：连续 3 天完成 ≥95% 且首次记住 ≥90% → 加 10%；记住率 80–90% → 保持；完成 <70% 或记住 <80% → 减 15%，先巩固。到期复习超过基线 4 倍时当天只复习。每天最多变 20%，范围 \(d.range.lowerBound)–\(d.range.upperBound)。")
                .font(.system(size: 11.5)).foregroundStyle(Theme.sub).lineSpacing(2)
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

    private func mini(title: String, value: String, foot: String) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(title).font(.system(size: 12)).foregroundStyle(Theme.sub)
            Text(value).font(.system(size: 26, weight: .semibold, design: .rounded)).foregroundStyle(Theme.ink)
            Text(foot).font(.system(size: 12)).foregroundStyle(Theme.sub)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.white, in: RoundedRectangle(cornerRadius: 16))
        .shadow(color: Theme.ink.opacity(0.06), radius: 10, y: 2)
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

    private func weekCard(today: DayRecord) -> some View {
        let records = model.dayRecords()
        let byDay = Dictionary(uniqueKeysWithValues: records.map { ($0.day, $0) })
        let days: [(String, String)] = (0..<7).reversed().map { back in
            let date = model.now.addingTimeInterval(-Double(back) * 86400)
            let key = model.calendar.dayKey(date)
            let f = DateFormatter()
            f.locale = Locale(identifier: "zh_CN")
            f.dateFormat = "EEE"
            return (key, back == 0 ? "今天" : f.string(from: date))
        }
        let maxV = max(days.compactMap { byDay[$0.0].map { max($0.recommended, $0.newLearned) } }.max() ?? 1, 1)
        return VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 6) {
                Text("近 7 天").font(.system(size: 14, weight: .bold))
                Text("灰=推荐　深=完成").font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
            HStack(alignment: .bottom, spacing: 12) {
                ForEach(days, id: \.0) { key, label in
                    let r = byDay[key]
                    VStack(spacing: 4) {
                        ZStack(alignment: .bottom) {
                            RoundedRectangle(cornerRadius: 5).fill(Theme.line)
                                .frame(height: barH(r?.recommended ?? 0, maxV))
                            RoundedRectangle(cornerRadius: 5).fill(Theme.ink)
                                .frame(height: barH(min(r?.newLearned ?? 0, max(r?.recommended ?? 0, r?.newLearned ?? 0)), maxV))
                            if key == today.day {
                                RoundedRectangle(cornerRadius: 5)
                                    .strokeBorder(Theme.coral, style: StrokeStyle(lineWidth: 2, dash: [4, 3]))
                                    .frame(height: barH(max(r?.recommended ?? 0, 1), maxV))
                            }
                        }
                        .frame(height: 64, alignment: .bottom)
                        Text(label).font(.system(size: 10)).foregroundStyle(Theme.faint)
                    }
                    .frame(maxWidth: .infinity)
                }
            }
        }
        .foregroundStyle(Theme.ink)
        .card()
    }

    private func barH(_ v: Int, _ maxV: Int) -> CGFloat { v <= 0 ? 2 : CGFloat(v) / CGFloat(maxV) * 62 }

    @ViewBuilder
    private func startButton(due: Int, newLeft: Int) -> some View {
        let available = model.newWordIds(count: newLeft).count
        if due + available > 0 {
            Button("开始今天 · 约 \(model.estimatedMinutes(reviews: due, new: available)) 分钟") {
                session = StudySession(model: model, kind: .today)
            }
            .buttonStyle(PrimaryButtonStyle())
            .accessibilityIdentifier("today.start")
        } else {
            VStack(spacing: 8) {
                Text("今天的任务完成了 🎉").font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                Button("再学 5 个新词") { session = StudySession(model: model, kind: .extraNew(5)) }
                    .buttonStyle(PrimaryButtonStyle(color: Theme.ink))
                    .disabled(model.newWordIds(count: 1).isEmpty)
            }
            .frame(maxWidth: .infinity)
        }
    }
}
