import SwiftUI
import RootCore

@main
struct RootMindApp: App {
    @StateObject private var model: AppModel
    @Environment(\.scenePhase) private var scenePhase

    init() {
        let args = ProcessInfo.processInfo.arguments
        let uiTest = args.contains("-uitest")
        let defaults = uiTest ? UserDefaults(suiteName: "rootmind.uitest")! : .standard
        if uiTest { defaults.removePersistentDomain(forName: "rootmind.uitest") }
        let m = AppModel(inMemory: uiTest, defaults: defaults)
        if args.contains("-uitest-seed") { DemoSeed.apply(to: m) }
        _model = StateObject(wrappedValue: m)
    }

    var body: some Scene {
        WindowGroup {
            MainTabView()
                .environmentObject(model)
                .tint(Theme.coral)
                .preferredColorScheme(.light)
                .onAppear { model.refreshToday() }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { model.refreshToday() }
        }
    }
}

struct MainTabView: View {
    @EnvironmentObject var model: AppModel
    @State private var tab = 0

    var body: some View {
        TabView(selection: $tab) {
            TodayView().tabItem { Label("今日", systemImage: "circle.circle.fill") }.tag(0)
            RootListView().tabItem { Label("词根", systemImage: "tree") }.tag(1)
            PracticeView().tabItem { Label("题型", systemImage: "pencil.and.list.clipboard") }.tag(2)
            CurveView().tabItem { Label("曲线", systemImage: "chart.bar.xaxis") }.tag(3)
            SettingsView().tabItem { Label("我的", systemImage: "gearshape") }.tag(4)
        }
    }
}
