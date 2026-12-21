import SwiftUI
import RootCore

@main
struct RootMindApp: App {
    @StateObject private var loader = AppLoader()
    @Environment(\.scenePhase) private var scenePhase

    var body: some Scene {
        WindowGroup {
            Group {
                if let model = loader.model {
                    MainTabView()
                        .environmentObject(model)
                        .onAppear { model.refreshToday() }
                } else {
                    LaunchPlaceholder()
                }
            }
            .tint(Theme.coral)
            .preferredColorScheme(.light)
            .task { await loader.load() }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { loader.model?.refreshToday() }
        }
    }
}

/// Builds the AppModel: the word bank (several MB of JSON, thousands of words) is decoded and indexed on a
/// background thread; only the SwiftData container and settings are set up on the main actor.
@MainActor
final class AppLoader: ObservableObject {
    @Published private(set) var model: AppModel?
    private var started = false

    func load() async {
        guard !started else { return }
        started = true
        let t0 = Date()
        let prepared = await Task.detached(priority: .userInitiated) { PreparedContent.loadBundled() }.value
        let args = ProcessInfo.processInfo.arguments
        let uiTest = args.contains("-uitest")
        let defaults = uiTest ? UserDefaults(suiteName: "rootmind.uitest")! : .standard
        if uiTest { defaults.removePersistentDomain(forName: "rootmind.uitest") }
        let m = AppModel(prepared: prepared, inMemory: uiTest, defaults: defaults)
        if args.contains("-uitest-seed") { DemoSeed.apply(to: m) }
        if uiTest, let i = args.firstIndex(of: "-uitest-cap"), i + 1 < args.count { m.sessionCap = Int(args[i + 1]) }
        if uiTest, let i = args.firstIndex(of: "-uitest-word"), i + 1 < args.count { m.uiTestWordId = args[i + 1] }
        #if DEBUG
        print("RootMind: content ready in \(Int(Date().timeIntervalSince(t0) * 1000)) ms (\(m.totalWordCount) words)")
        #endif
        model = m
    }
}

/// Shown for the fraction of a second the word bank takes to load.
struct LaunchPlaceholder: View {
    var body: some View {
        VStack(spacing: 12) {
            Text("根记").font(.system(size: 34, weight: .heavy)).foregroundStyle(Theme.ink)
            ProgressView().tint(Theme.coral)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Theme.bg)
    }
}

struct MainTabView: View {
    @EnvironmentObject var model: AppModel
    @State private var tab = 0
    @State private var uiTestWord: Word?

    var body: some View {
        TabView(selection: $tab) {
            TodayView().tabItem { Label("今日", systemImage: "circle.circle.fill") }.tag(0)
            RootListView().tabItem { Label("词根", systemImage: "tree") }.tag(1)
            SettingsView().tabItem { Label("我的", systemImage: "person.crop.circle") }.tag(2)
        }
        .sheet(item: $uiTestWord) { WordDetailSheet(word: $0) }
        .onAppear {
            if let id = model.uiTestWordId { model.uiTestWordId = nil; uiTestWord = model.wordsById[id] }
        }
    }
}
