import XCTest

final class RootMindUITests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    func launch(seed: Bool) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-uitest"] + (seed ? ["-uitest-seed"] : [])
        app.launch()
        return app
    }

    func testLaunchShowsTodayAndTabs() {
        let app = launch(seed: false)
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 15))
        XCTAssertTrue(app.staticTexts["today.quota"].exists)
        for tab in ["词根", "题型", "曲线", "我的"] {
            app.tabBars.buttons[tab].tap()
        }
        XCTAssertTrue(app.navigationBars["我的"].waitForExistence(timeout: 5))
    }

    func testStudyOneNewWord() {
        let app = launch(seed: false)
        let start = app.buttons["today.start"]
        XCTAssertTrue(start.waitForExistence(timeout: 15))
        start.tap()
        let good = app.buttons["grade.3"]
        XCTAssertTrue(good.waitForExistence(timeout: 5))
        good.tap()
        app.buttons["session.close"].tap()
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 5))
    }

    func testAffixLibraryAndChipTap() {
        let app = launch(seed: false)
        app.tabBars.buttons["词根"].tap()
        let seg = app.segmentedControls.buttons["后缀"]
        XCTAssertTrue(seg.waitForExistence(timeout: 15))
        seg.tap()
        let ion = app.buttons["affix.suffix:ion"]
        XCTAssertTrue(ion.waitForExistence(timeout: 5))
        ion.tap()
        XCTAssertTrue(app.buttons["affix.review"].waitForExistence(timeout: 5))
        XCTAssertTrue(app.staticTexts["构成 名词 n."].exists)
        app.navigationBars.buttons.element(boundBy: 0).tap()

        // Study card: tapping a prefix / suffix block opens its affix page.
        app.tabBars.buttons["今日"].tap()
        let start = app.buttons["today.start"]
        XCTAssertTrue(start.waitForExistence(timeout: 5))
        start.tap()
        let chip = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@", "chip.")).firstMatch
        var tries = 0
        while !chip.waitForExistence(timeout: 2) && tries < 8 {
            let good = app.buttons["grade.3"]
            if good.exists { good.tap() } else if app.buttons["session.reveal"].exists { app.buttons["session.reveal"].tap() }
            tries += 1
        }
        XCTAssertTrue(chip.exists)
        chip.tap()
        let title = app.navigationBars.matching(NSPredicate(format: "identifier CONTAINS %@", " · ")).firstMatch
        XCTAssertTrue(title.waitForExistence(timeout: 5))
        XCTAssertFalse(app.buttons["affix.review"].exists) // no nested session from inside a session
    }

    /// Saves App Store-style screenshots when SHOT_DIR is set (CI passes TEST_RUNNER_SHOT_DIR).
    func testCaptureScreenshots() throws {
        let dir = ProcessInfo.processInfo.environment["SHOT_DIR"] ?? ""
        let app = launch(seed: true)
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 15))
        shot(app, "1-today", dir)

        app.buttons["today.start"].tap()
        // Advance to a new word with the full card visible (reviews come first and hide the answer).
        let reveal = app.buttons["session.reveal"]
        if reveal.waitForExistence(timeout: 3) { reveal.tap() }
        XCTAssertTrue(app.buttons["grade.3"].waitForExistence(timeout: 5))
        shot(app, "2-card", dir)
        app.buttons["session.close"].tap()

        app.tabBars.buttons["词根"].tap()
        let spect = app.buttons["root.spect"]
        XCTAssertTrue(spect.waitForExistence(timeout: 5))
        spect.tap()
        XCTAssertTrue(app.buttons["tree.review"].waitForExistence(timeout: 5))
        shot(app, "3-tree", dir)

        // Prefix / suffix libraries (词根 tab → segmented control).
        app.navigationBars.buttons.element(boundBy: 0).tap()
        let prefixSeg = app.segmentedControls.buttons["前缀"]
        XCTAssertTrue(prefixSeg.waitForExistence(timeout: 5))
        prefixSeg.tap()
        let inPrefix = app.buttons["affix.prefix:in"]
        XCTAssertTrue(inPrefix.waitForExistence(timeout: 5))
        shot(app, "7-prefix-list", dir)
        inPrefix.tap()
        XCTAssertTrue(app.buttons["affix.review"].waitForExistence(timeout: 5))
        shot(app, "8-prefix-detail", dir)
        app.navigationBars.buttons.element(boundBy: 0).tap()
        app.segmentedControls.buttons["后缀"].tap()
        XCTAssertTrue(app.buttons["affix.suffix:ion"].waitForExistence(timeout: 5))
        shot(app, "9-suffix-list", dir)

        app.tabBars.buttons["题型"].tap()
        let para = app.buttons["para.p01"]
        XCTAssertTrue(para.waitForExistence(timeout: 5))
        para.tap()
        XCTAssertTrue(app.staticTexts["cloze.status"].waitForExistence(timeout: 5))
        app.typeText("cess")
        app.typeText("ac")
        shot(app, "4-complete-the-words", dir)
        // The keyboard covers the tab bar: go back first (this also ends editing).
        app.navigationBars.buttons.element(boundBy: 0).tap()
        XCTAssertTrue(para.waitForExistence(timeout: 5))

        app.tabBars.buttons["我的"].tap()
        let bank = app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH %@", "选择词库")).firstMatch
        // The 词库 section sits below the fold of the settings form (lazy list): scroll until it appears.
        var tries = 0
        while !bank.waitForExistence(timeout: 2) && tries < 4 {
            app.swipeUp()
            tries += 1
        }
        XCTAssertTrue(bank.exists)
        bank.tap()
        XCTAssertTrue(app.buttons["tier.2"].waitForExistence(timeout: 5))
        shot(app, "5-wordbank", dir)

        app.tabBars.buttons["曲线"].tap()
        sleep(1)
        shot(app, "6-curve", dir)
    }

    private func shot(_ app: XCUIApplication, _ name: String, _ dir: String) {
        let s = XCUIScreen.main.screenshot()
        let a = XCTAttachment(screenshot: s)
        a.name = name
        a.lifetime = .keepAlways
        add(a)
        guard !dir.isEmpty else { return }
        try? FileManager.default.createDirectory(atPath: dir, withIntermediateDirectories: true)
        try? s.pngRepresentation.write(to: URL(fileURLWithPath: dir).appendingPathComponent(name + ".png"))
    }
}
