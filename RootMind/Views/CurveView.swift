import SwiftUI
import Charts
import RootCore

struct CurveView: View {
    @EnvironmentObject var model: AppModel

    var body: some View {
        let _ = model.revision
        let forecast = model.forecast(days: 7)
        let records = Array(model.dayRecords().suffix(7))
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 12) {
                    HStack(spacing: 10) {
                        stat("已学", model.learnedCount)
                        stat("熟练", model.masteredCount)
                        stat("学习中", max(model.learnedCount - model.masteredCount, 0))
                        stat("未学", model.remainingNewCount)
                    }
                    VStack(alignment: .leading, spacing: 8) {
                        Text("未来 7 天到期复习").font(.system(size: 14, weight: .bold))
                        Chart {
                            ForEach(Array(forecast.enumerated()), id: \.offset) { i, n in
                                BarMark(x: .value("天", dayLabel(i)), y: .value("到期", n))
                                    .foregroundStyle(i == 0 ? Theme.coral : Theme.ink)
                                    .annotation(position: .top) { Text("\(n)").font(.system(size: 10)).foregroundStyle(Theme.sub) }
                            }
                        }
                        .frame(height: 160)
                        Text("今天（含逾期）\(forecast.first ?? 0) 个 · 7 天合计 \(forecast.reduce(0, +)) 个")
                            .font(.system(size: 12)).foregroundStyle(Theme.sub)
                    }
                    .card()
                    VStack(alignment: .leading, spacing: 6) {
                        Text("记忆状态").font(.system(size: 14, weight: .bold))
                        if let r = model.averageRecall {
                            Text("已学词当前平均记住概率 \(Int((r * 100).rounded()))%（目标 \(Int((model.targetRetention * 100).rounded()))%）")
                                .font(.system(size: 13))
                            Text("如果今天不复习，到明天预计会忘掉约 \(model.forgettingIfSkipped) 个词")
                                .font(.system(size: 13)).foregroundStyle(Theme.red)
                        } else {
                            Text("学几个词之后，这里会显示你的遗忘曲线。").font(.system(size: 13)).foregroundStyle(Theme.sub)
                        }
                    }
                    .card()
                    if records.contains(where: { $0.firstTryTotal > 0 }) {
                        VStack(alignment: .leading, spacing: 8) {
                            Text("近 7 天首次记住率").font(.system(size: 14, weight: .bold))
                            Chart {
                                ForEach(records.filter { $0.firstTryTotal > 0 }, id: \.day) { r in
                                    LineMark(x: .value("日", String(r.day.suffix(5))), y: .value("记住率", Double(r.firstTryGood) / Double(r.firstTryTotal) * 100))
                                        .foregroundStyle(Theme.coral)
                                    PointMark(x: .value("日", String(r.day.suffix(5))), y: .value("记住率", Double(r.firstTryGood) / Double(r.firstTryTotal) * 100))
                                        .foregroundStyle(Theme.coral)
                                }
                                RuleMark(y: .value("目标", 90)).foregroundStyle(Theme.green.opacity(0.6)).lineStyle(StrokeStyle(dash: [4, 3]))
                            }
                            .chartYScale(domain: 50...100)
                            .frame(height: 150)
                        }
                        .card()
                    }
                    planCard
                }
                .foregroundStyle(Theme.ink)
                .padding(.horizontal, 18).padding(.bottom, 16)
            }
            .background(Theme.bg)
            .navigationTitle("曲线")
        }
    }

    private var planCard: some View {
        let daily = max(model.today.standing, 1)
        let remain = model.remainingNewCount
        let days = Int((Double(remain) / Double(daily)).rounded(.up))
        return VStack(alignment: .leading, spacing: 6) {
            Text("考前进度").font(.system(size: 14, weight: .bold))
            Text("本版词库还剩 \(remain) 个新词，按每天约 \(daily) 个，约 \(days) 天学完。").font(.system(size: 13))
            if let left = model.daysToExam {
                if let s = ExamPlanner.suggestedBaseline(remaining: remain, daysLeft: left, currentDaily: daily, sundayReviewOnly: model.sundayReviewOnly) {
                    Text("距考试 \(left) 天，按现在速度来不及。建议把基线提到 \(s)（由你决定，不会自动改）。")
                        .font(.system(size: 13)).foregroundStyle(Theme.red)
                } else {
                    Text("距考试 \(left) 天，按现在速度来得及。").font(.system(size: 13)).foregroundStyle(Theme.deltaFg)
                }
            } else {
                Text("在「我的」里填考试日期，这里会算考前能否学完。").font(.system(size: 12)).foregroundStyle(Theme.sub)
            }
        }
        .card()
    }

    private func dayLabel(_ i: Int) -> String {
        if i == 0 { return "今天" }
        if i == 1 { return "明天" }
        let d = model.now.addingTimeInterval(Double(i) * 86400)
        let f = DateFormatter()
        f.dateFormat = "M/d"
        return f.string(from: d)
    }

    private func stat(_ t: String, _ v: Int) -> some View {
        VStack(spacing: 2) {
            Text("\(v)").font(.system(size: 20, weight: .bold, design: .rounded))
            Text(t).font(.system(size: 11)).foregroundStyle(Theme.sub)
        }
        .frame(maxWidth: .infinity).padding(.vertical, 10)
        .background(Color.white, in: RoundedRectangle(cornerRadius: 14))
    }
}
