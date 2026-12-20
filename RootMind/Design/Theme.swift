import SwiftUI
import RootCore

/// OiOi colours from the approved mockups (s1–s5).
enum Theme {
    static let bg = Color(hex: 0xF6F3EE)
    static let ink = Color(hex: 0x1D2A44)
    static let sub = Color(hex: 0x7A8195)
    static let faint = Color(hex: 0x9AA0AD)
    static let line = Color(hex: 0xE3E6EE)
    static let coral = Color(hex: 0xFF6B4A)
    static let prefix = Color(hex: 0x4A7CF0)
    static let root = Color(hex: 0xFF8A3D)
    static let suffix = Color(hex: 0x2BB673)
    static let link = Color(hex: 0xB4BAC6)
    static let chip = Color(hex: 0xEEF2F9)
    static let green = Color(hex: 0x2BB673)
    static let amber = Color(hex: 0xF5A524)
    static let red = Color(hex: 0xE5484D)
    static let deltaBg = Color(hex: 0xE6F7EE)
    static let deltaFg = Color(hex: 0x1A9A5C)

    static func color(for kind: Morpheme.Kind) -> Color {
        switch kind {
        case .prefix: return prefix
        case .root: return root
        case .suffix: return suffix
        case .link: return link
        }
    }

    static func color(for m: Mastery) -> Color {
        switch m {
        case .mastered: return green
        case .learning: return amber
        case .unlearned: return Color(hex: 0xC3C8D3)
        }
    }

    static func gradeColor(_ r: Rating) -> Color {
        switch r {
        case .again: return red
        case .hard: return amber
        case .good: return green
        case .easy: return ink
        }
    }

    static func tierColor(_ level: Int) -> Color {
        [faint, coral, prefix, ink][min(max(level - 1, 0), 3)]
    }
}

extension Color {
    init(hex: UInt32) {
        self.init(.sRGB, red: Double((hex >> 16) & 0xFF) / 255, green: Double((hex >> 8) & 0xFF) / 255,
                  blue: Double(hex & 0xFF) / 255, opacity: 1)
    }
}

struct CardStyle: ViewModifier {
    func body(content: Content) -> some View {
        content
            .padding(.horizontal, 16).padding(.vertical, 14)
            .frame(maxWidth: .infinity, alignment: .leading)
            // Shadow on the background shape only, not on the composited content (text, controls): far cheaper to
            // render, which matters on the GPU-less CI simulator.
            .background(
                RoundedRectangle(cornerRadius: 18, style: .continuous)
                    .fill(Color.white)
                    .shadow(color: Theme.ink.opacity(0.06), radius: 10, y: 2)
            )
    }
}

extension View {
    func card() -> some View { modifier(CardStyle()) }
}

struct Chip: View {
    var text: String
    var body: some View {
        Text(text)
            .font(.system(size: 12))
            .padding(.horizontal, 9).padding(.vertical, 4)
            .background(Theme.chip, in: Capsule())
            .foregroundStyle(Theme.ink)
    }
}

struct PrimaryButtonStyle: ButtonStyle {
    var color: Color = Theme.coral
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.system(size: 17, weight: .bold))
            .foregroundStyle(.white)
            .frame(maxWidth: .infinity)
            .padding(.vertical, 14)
            .background(color.opacity(configuration.isPressed ? 0.8 : 1), in: RoundedRectangle(cornerRadius: 14, style: .continuous))
    }
}

/// Wrapping row layout (chips, Complete-the-Words tokens).
struct FlowLayout: Layout {
    var spacing: CGFloat = 6
    var lineSpacing: CGFloat = 6

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let maxW = proposal.width ?? .infinity
        var x: CGFloat = 0, y: CGFloat = 0, lineH: CGFloat = 0, widest: CGFloat = 0
        for v in subviews {
            let s = v.sizeThatFits(.unspecified)
            // 1-pt tolerance: the parent may round the proposed width down by a fraction of a point; that must not wrap a line.
            if x > 0 && x + s.width > maxW + 1 {
                y += lineH + lineSpacing
                x = 0
                lineH = 0
            }
            x += s.width + spacing
            lineH = max(lineH, s.height)
            widest = max(widest, x - spacing)
        }
        return CGSize(width: min(widest, maxW), height: y + lineH)
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        var x = bounds.minX, y = bounds.minY, lineH: CGFloat = 0
        for v in subviews {
            let s = v.sizeThatFits(.unspecified)
            if x > bounds.minX && x + s.width > bounds.maxX + 1 {
                y += lineH + lineSpacing
                x = bounds.minX
                lineH = 0
            }
            v.place(at: CGPoint(x: x, y: y), proposal: ProposedViewSize(s))
            x += s.width + spacing
            lineH = max(lineH, s.height)
        }
    }
}
