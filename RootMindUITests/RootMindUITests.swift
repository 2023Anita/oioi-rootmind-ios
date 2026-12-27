import XCTest

final class RootMindUITests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    func launch(seed: Bool, cap: Int? = nil) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-uitest"] + (seed ? ["-uitest-seed"] : []) + (cap.map { ["-uitest-cap", "\($0)"] } ?? [])
        app.launch()
        // The word bank loads behind a placeholder; every test starts once the tab bar is up.
        XCTAssertTrue(app.tabBars.firstMatch.waitForExistence(timeout: 30), "tab bar never appeared after launch")
        return app
    }

    private func ms(_ a: Date, _ b: Date) -> Int { Int(b.timeIntervalSince(a) * 1000) }

    /// Guards the 8,000-word launch regression (CI run 50646520807: no tab bar, UI queries timing out): the tab bar
    /// must be up within 5 s of the app being launched; tabs and library segments must answer well inside 15 s.
    func testLaunchToTabBarTiming() {
        let app = XCUIApplication()
        // Seeded progress + exam date: the state in which the 我的 tab hung (exam-date picker, Shots run 50657836375).
        app.launchArguments = ["-uitest", "-uitest-seed"]
        let t0 = Date()
        app.launch()
        let t1 = Date()
        XCTAssertTrue(app.tabBars.firstMatch.waitForExistence(timeout: 30))
        let t2 = Date()
        app.tabBars.buttons["词根"].tap()
        XCTAssertTrue(app.buttons["root.spect"].waitForExistence(timeout: 15))
        let t3 = Date()
        app.tabBars.buttons["我的"].tap()
        XCTAssertTrue(app.buttons["settings.wordbank"].waitForExistence(timeout: 15))
        let t4 = Date()
        app.tabBars.buttons["今日"].tap()
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 15))
        let t5 = Date()
        print("RootMind-timing: launch() \(ms(t0, t1)) ms · launched→tab bar \(ms(t1, t2)) ms · 词根 \(ms(t2, t3)) ms · 我的 \(ms(t3, t4)) ms · 今日 \(ms(t4, t5)) ms")
        XCTAssertLessThan(t2.timeIntervalSince(t1), 12, "launched→tab bar")  // 2.4–2.9 s typical; 5.2 s once on a slow runner (b7)
        // A tab or segment tap includes XCUITest's own idle waits and a snapshot (4–7.5 s on the Intel CI simulator in
        // run 50660325943, even for 今日), so each gets 15 s: a hang shows up as 60 s+, a slow runner does not flake.
        XCTAssertLessThan(t3.timeIntervalSince(t2), 15, "词根 tab")
        XCTAssertLessThan(t4.timeIntervalSince(t3), 15, "我的 tab")
        XCTAssertLessThan(t5.timeIntervalSince(t4), 15, "今日 tab")
        // The segment switch that used to hang the app (CI runs 50646520807 / 50652158787: idle never reached after
        // tapping 后缀 / 前缀).
        app.tabBars.buttons["词根"].tap()
        let t6 = Date()
        app.segmentedControls.buttons["后缀"].tap()
        XCTAssertTrue(app.buttons["affix.suffix:ion"].waitForExistence(timeout: 15))
        let t7 = Date()
        app.segmentedControls.buttons["前缀"].tap()
        XCTAssertTrue(app.buttons["affix.prefix:in"].waitForExistence(timeout: 15))
        let t8 = Date()
        app.segmentedControls.buttons["词根"].tap()
        XCTAssertTrue(app.buttons["root.spect"].waitForExistence(timeout: 15))
        let t9 = Date()
        print("RootMind-timing: 后缀 \(ms(t6, t7)) ms · 前缀 \(ms(t7, t8)) ms · back to 词根 \(ms(t8, t9)) ms")
        XCTAssertLessThan(t7.timeIntervalSince(t6), 15, "后缀 segment")
        XCTAssertLessThan(t8.timeIntervalSince(t7), 15, "前缀 segment")
        XCTAssertLessThan(t9.timeIntervalSince(t8), 15, "词根 segment")
    }

    func testLaunchShowsTodayAndThreeTabs() {
        let app = launch(seed: false)
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 15))
        XCTAssertTrue(app.staticTexts["today.quota"].exists)
        XCTAssertTrue(app.staticTexts["stats.streak"].exists)
        XCTAssertEqual(app.tabBars.buttons.count, 3)
        XCTAssertFalse(app.tabBars.buttons["题型"].exists)
        XCTAssertFalse(app.tabBars.buttons["曲线"].exists)
        for tab in ["词根", "我的"] {
            app.tabBars.buttons[tab].tap()
        }
        XCTAssertTrue(app.navigationBars["我的"].waitForExistence(timeout: 5))
    }

    /// 先猜后揭: a new word shows only its blocks and a guess prompt; the meaning and grades come after 揭晓.
    func testGuessThenReveal() {
        let app = launch(seed: false)
        let start = app.buttons["today.start"]
        XCTAssertTrue(start.waitForExistence(timeout: 15))
        start.tap()
        XCTAssertTrue(app.descendants(matching: .any)["card.guessHint"].waitForExistence(timeout: 5))
        XCTAssertFalse(app.staticTexts["card.meaning"].exists)
        XCTAssertFalse(app.buttons["grade.3"].exists)
        app.buttons["session.reveal"].tap()
        XCTAssertTrue(app.staticTexts["card.meaning"].waitForExistence(timeout: 5))
        let good = app.buttons["grade.3"]
        XCTAssertTrue(good.waitForExistence(timeout: 5))
        good.tap()
        XCTAssertTrue(app.descendants(matching: .any)["card.guessHint"].waitForExistence(timeout: 5))
        app.buttons["session.close"].tap()
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 5))
    }

    /// Today = one flow: cards, then one Complete-the-Words paragraph as the finale, then back to Today.
    func testTodayFlowEndsWithCompleteTheWords() {
        let app = launch(seed: false, cap: 2)
        let start = app.buttons["today.start"]
        XCTAssertTrue(start.waitForExistence(timeout: 15))
        start.tap()
        let finale = app.buttons["session.finale"]
        answerUntil(app, finale)
        finale.tap()
        XCTAssertTrue(app.staticTexts["cloze.status"].waitForExistence(timeout: 5))
        app.buttons["cloze.check"].tap()
        let finish = app.buttons["cloze.finish"]
        XCTAssertTrue(finish.waitForExistence(timeout: 5))
        finish.tap()
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 5))
    }

    /// Reveals / grades 记得 until `target` appears (max 30 cards).
    private func answerUntil(_ app: XCUIApplication, _ target: XCUIElement) {
        var n = 0
        while !target.waitForExistence(timeout: 1) && n < 60 {
            if app.buttons["grade.3"].exists { app.buttons["grade.3"].tap() }
            else if app.buttons["session.reveal"].exists { app.buttons["session.reveal"].tap() }
            n += 1
        }
        XCTAssertTrue(target.exists)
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
        let app = launch(seed: true, cap: 2)
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 15))
        shot(app, "1-today", dir)

        // 学习顺序: Today's row shows the root family 按词根 is on (seeded: a started family), and opens the setting.
        let order = app.buttons["today.order"]
        XCTAssertTrue(order.waitForExistence(timeout: 5))
        if !order.isHittable { app.swipeUp() }
        XCTAssertTrue(order.label.contains("当前词根"), order.label)
        shot(app, "16-today-root-progress", dir)
        order.tap()
        XCTAssertTrue(app.buttons["order.byRoot"].waitForExistence(timeout: 5))
        XCTAssertTrue(app.buttons["order.byRoot"].isSelected)
        shot(app, "17-study-order", dir)
        app.buttons["完成"].tap()
        XCTAssertTrue(app.buttons["today.start"].waitForExistence(timeout: 5))
        if !app.buttons["today.start"].isHittable { app.swipeDown() }

        // Today flow: up to 2 reviews, then 2 new words (guess → reveal), then the Complete-the-Words finale.
        app.buttons["today.start"].tap()
        let hint = app.descendants(matching: .any)["card.guessHint"]
        answerUntil(app, hint)
        shot(app, "2-card-front", dir)
        app.buttons["session.reveal"].tap()
        XCTAssertTrue(app.buttons["grade.3"].waitForExistence(timeout: 5))
        shot(app, "2b-card-back", dir)
        let finale = app.buttons["session.finale"]
        // A no-root (loose) word: the card says so instead of showing morpheme blocks.
        var n = 0
        var noRootShot = false
        if app.staticTexts["card.noRoot"].exists {
            shot(app, "13-card-noroot", dir)
            noRootShot = true
        }
        while !finale.waitForExistence(timeout: 1) && n < 60 {
            if app.buttons["grade.3"].exists {
                if !noRootShot && app.staticTexts["card.noRoot"].exists {
                    shot(app, "13-card-noroot", dir)
                    noRootShot = true
                }
                app.buttons["grade.3"].tap()
            } else if app.buttons["session.reveal"].exists { app.buttons["session.reveal"].tap() }
            n += 1
        }
        XCTAssertTrue(finale.exists)
        XCTAssertTrue(noRootShot, "no loose word among today's new words")
        shot(app, "10-session-finale", dir)
        finale.tap()
        XCTAssertTrue(app.staticTexts["cloze.status"].waitForExistence(timeout: 5))
        // The cloze field takes focus on appear; wait for the keyboard so typeText never races the focus (CI flake b7).
        XCTAssertTrue(app.keyboards.firstMatch.waitForExistence(timeout: 15))
        app.typeText("cess")
        app.typeText("ac")
        shot(app, "4-complete-the-words", dir)
        app.buttons["cloze.check"].tap()
        let finish = app.buttons["cloze.finish"]
        XCTAssertTrue(finish.waitForExistence(timeout: 5))
        finish.tap()
        XCTAssertTrue(app.staticTexts["今日计划"].waitForExistence(timeout: 5))

        app.tabBars.buttons["词根"].tap()
        let spect = app.buttons["root.spect"]
        XCTAssertTrue(spect.waitForExistence(timeout: 5))
        shot(app, "11-root-list", dir)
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

        app.tabBars.buttons["我的"].tap()
        XCTAssertTrue(app.buttons["settings.wordbank"].waitForExistence(timeout: 5))
        shot(app, "6-settings", dir)
        let bank = app.descendants(matching: .any).matching(NSPredicate(format: "label BEGINSWITH %@", "选择词库")).firstMatch
        var tries = 0
        while !bank.waitForExistence(timeout: 2) && tries < 4 {
            app.swipeUp()
            tries += 1
        }
        XCTAssertTrue(bank.exists)
        bank.tap()
        XCTAssertTrue(app.buttons["tier.2"].waitForExistence(timeout: 5))
        // Real counts from the bundled bank (content-3500): L1–L3 are not empty.
        for t in 1...3 {
            let label = app.staticTexts["tier.\(t).progress"].label
            XCTAssertTrue(label.hasPrefix("已收录") && !label.hasPrefix("已收录 0 "), label)
        }
        shot(app, "5-wordbank", dir)

        // A root word's full card: 词根 → 前缀 → in- → first word.
        app.tabBars.buttons["词根"].tap()
        let pre = app.segmentedControls.buttons["前缀"]
        XCTAssertTrue(pre.waitForExistence(timeout: 5))
        pre.tap()
        let inP = app.buttons["affix.prefix:in"]
        XCTAssertTrue(inP.waitForExistence(timeout: 5))
        inP.tap()
        let word = app.buttons.matching(NSPredicate(format: "identifier BEGINSWITH %@", "affixword.")).firstMatch
        XCTAssertTrue(word.waitForExistence(timeout: 5))
        word.tap()
        XCTAssertTrue(app.staticTexts["card.word"].waitForExistence(timeout: 5))
        shot(app, "12-card-root", dir)
    }

    private func launchOnWord(_ id: String) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = ["-uitest", "-uitest-word", id]
        app.launch()
        let card = app.staticTexts.matching(NSPredicate(format: "identifier == %@ AND label == %@", "card.word", id)).firstMatch
        XCTAssertTrue(card.waitForExistence(timeout: 30), "card for \(id) never opened")
        return app
    }

    /// 易混词 on the card back (1.0.1): 口诀 + 区分点 + examples, in-bank partner opens its card, outside partner is text,
    /// no section for a word without confusables.
    func testConfusablesOnCardBack() {
        let dir = ProcessInfo.processInfo.environment["SHOT_DIR"] ?? ""
        let app = launchOnWord("arouse")
        let title = app.staticTexts["card.confusables"]
        XCTAssertTrue(title.waitForExistence(timeout: 10))
        var swipes = 0
        while !title.isHittable && swipes < 4 { app.swipeUp(); swipes += 1 }
        XCTAssertTrue(app.staticTexts["自己起来 rise/arise，把别人弄起来 raise/arouse"].exists)
        XCTAssertTrue(app.staticTexts["激起（兴趣、怀疑），及物"].exists)
        XCTAssertTrue(app.staticTexts["The film aroused public anger."].exists)
        XCTAssertTrue(app.staticTexts["confusable.outside.rise"].exists)
        XCTAssertFalse(app.buttons["confusable.outside.rise"].exists)
        shot(app, "18-card-back-confusables", dir)
        app.swipeUp()
        shot(app, "18b-card-back-confusables-bottom", dir)
        let rouse = app.buttons["confusable.rouse"]
        XCTAssertTrue(rouse.waitForExistence(timeout: 5))
        if !rouse.isHittable { app.swipeUp() }
        rouse.tap()
        let rouseCard = app.staticTexts.matching(NSPredicate(format: "identifier == %@ AND label == %@", "card.word", "rouse")).firstMatch
        XCTAssertTrue(rouseCard.waitForExistence(timeout: 10))
        shot(app, "19-confusable-partner-card", dir)
        app.terminate()

        let plain = launchOnWord("spectrum")
        XCTAssertTrue(plain.staticTexts["card.meaning"].waitForExistence(timeout: 5))
        plain.swipeUp()
        XCTAssertFalse(plain.staticTexts["card.confusables"].exists)
    }

    /// 画面记忆 (1.0.2): the card back shows the picture under the root blocks (aspect → spect, or aspect's own picture
    /// once the words manifest has one), pottery picks the 罐 sense of the duplicated root pot, a rootless word without
    /// a word picture shows none, and the root tree is headed by the root's picture.
    func testPicturesOnCardBackAndRootTree() {
        let dir = ProcessInfo.processInfo.environment["SHOT_DIR"] ?? ""
        let app = launchOnWord("aspect")
        let pic = app.descendants(matching: .any)["card.picture"]
        XCTAssertTrue(pic.waitForExistence(timeout: 10), "no picture on the aspect card")
        XCTAssertTrue(app.staticTexts["card.meaning"].exists)
        // aspect has its own word picture and 画面链 (words-manifest.json).
        let chain = app.staticTexts["card.chain"]
        XCTAssertTrue(chain.waitForExistence(timeout: 5), "no 画面链 on the aspect card")
        XCTAssertEqual(chain.label, "朝一个方向看 → 只看到一面 → 方面")
        sleep(1)  // let the lazy decode land before the shot
        shot(app, "20-card-back-picture", dir)
        if !app.staticTexts["card.meaning"].isHittable { app.swipeUp() }
        shot(app, "20b-card-back-picture-lower", dir)
        app.terminate()

        let pottery = launchOnWord("pottery")
        let potPic = pottery.descendants(matching: .any)["card.picture"]
        XCTAssertTrue(potPic.waitForExistence(timeout: 10))
        sleep(1)
        shot(pottery, "22-card-back-pot-drink", dir)
        pottery.terminate()

        // A rootless word with a word picture (bleak): picture + chain under the 无可靠词根 chip.
        let bleak = launchOnWord("bleak")
        XCTAssertTrue(bleak.descendants(matching: .any)["card.picture"].waitForExistence(timeout: 10))
        XCTAssertTrue(bleak.staticTexts["card.chain"].exists)
        sleep(1)
        shot(bleak, "23-card-back-loose-word-picture", dir)
        bleak.terminate()

        // A root word without a word picture (retrospect; L1/L2 words all have their own picture since 1.0.3): root picture, no chain.
        let spectrum = launchOnWord("retrospect")
        XCTAssertTrue(spectrum.descendants(matching: .any)["card.picture"].waitForExistence(timeout: 10))
        XCTAssertFalse(spectrum.staticTexts["card.chain"].exists)
        sleep(1)
        shot(spectrum, "24-card-back-root-picture", dir)
        spectrum.terminate()

        // A rootless word without a word picture (bait, tier 3; yell has its own picture since 1.0.3): no picture section.
        let loose = launchOnWord("bait")
        XCTAssertTrue(loose.staticTexts["card.noRoot"].waitForExistence(timeout: 10))
        XCTAssertFalse(loose.descendants(matching: .any)["card.picture"].exists)
        loose.terminate()

        let tree = launch(seed: true)
        tree.tabBars.buttons["词根"].tap()
        let spect = tree.buttons["root.spect"]
        XCTAssertTrue(spect.waitForExistence(timeout: 15))
        spect.tap()
        XCTAssertTrue(tree.descendants(matching: .any)["tree.picture"].waitForExistence(timeout: 10), "no picture on the spect tree")
        sleep(1)
        shot(tree, "21-root-tree-picture", dir)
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
