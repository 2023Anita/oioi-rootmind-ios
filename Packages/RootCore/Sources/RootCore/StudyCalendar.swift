import Foundation

/// A study day runs from 04:00 to 04:00 local time, so late-night sessions count for the evening before.
public struct StudyCalendar: Sendable {
    public var dayStartHour: Int
    public var calendar: Calendar

    public init(dayStartHour: Int = 4, calendar: Calendar = .current) {
        self.dayStartHour = dayStartHour
        self.calendar = calendar
    }

    public func startOfStudyDay(_ date: Date) -> Date {
        let shifted = date.addingTimeInterval(-Double(dayStartHour) * 3600)
        let midnight = calendar.startOfDay(for: shifted)
        return calendar.date(byAdding: .hour, value: dayStartHour, to: midnight)!
    }

    public func endOfStudyDay(_ date: Date) -> Date {
        calendar.date(byAdding: .day, value: 1, to: startOfStudyDay(date))!
    }

    /// "2026-12-20"
    public func dayKey(_ date: Date) -> String {
        let d = calendar.dateComponents([.year, .month, .day], from: startOfStudyDay(date))
        return String(format: "%04d-%02d-%02d", d.year!, d.month!, d.day!)
    }

    public func isSunday(_ date: Date) -> Bool {
        calendar.component(.weekday, from: startOfStudyDay(date)) == 1
    }

    /// Whole study days from today until `exam` (0 on exam day, nil when past).
    public func daysUntil(_ exam: Date, from now: Date) -> Int? {
        let a = startOfStudyDay(now), b = startOfStudyDay(exam.addingTimeInterval(Double(dayStartHour) * 3600))
        let n = calendar.dateComponents([.day], from: a, to: b).day ?? 0
        return n >= 0 ? n : nil
    }
}
