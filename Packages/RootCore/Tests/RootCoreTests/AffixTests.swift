import XCTest
@testable import RootCore

final class AffixTests: XCTestCase {
    func testDedupeMergesMeaningsAndVariants() {
        let raw = [
            Affix(kind: "prefix", text: "a", meaning: "朝向"),
            Affix(kind: "prefix", text: "a", meaning: "朝向（=ad）"),
            Affix(kind: "prefix", text: "con", meaning: "一起"),
            Affix(kind: "prefix", text: "con", meaning: "加强/一起"),
            Affix(kind: "suffix", text: "a", meaning: "名词"),
        ]
        let d = AffixLibrary.dedupe(raw)
        XCTAssertEqual(d.count, 3)
        XCTAssertEqual(d[0].text, "a")
        XCTAssertEqual(d[0].meanings, ["朝向"])
        XCTAssertEqual(d[0].variantOf, ["ad"])
        XCTAssertEqual(d[0].meaning, "朝向")
        XCTAssertEqual(d[1].meanings, ["一起", "加强"])
        XCTAssertEqual(d[2].kind, "suffix") // same text, different kind stays separate
    }

    func testSplitVariants() {
        let (clean, v) = AffixLibrary.splitVariants("回到（=re-ad）")
        XCTAssertEqual(clean, "回到")
        XCTAssertEqual(v, ["re-ad"])
    }

    func testBundleHasOneEntryPerAffix() throws {
        let c = try ContentTests.bundle()
        let keys = c.affixes.map { "\($0.kind):\($0.text)" }
        XCTAssertEqual(keys.count, Set(keys).count)
        let lib = AffixLibrary.entries(c)
        XCTAssertEqual(lib.count, keys.count)
        let a = lib.filter { $0.kind == .prefix && $0.text == "a" }
        XCTAssertEqual(a.count, 1)
        XCTAssertEqual(a.first?.variantOf.first, "ad") // content-3500 also marks a- as a form of ab- / ex- (avert, amend)
        XCTAssertGreaterThan(lib.filter { $0.kind == .prefix }.count, 50)
        XCTAssertGreaterThan(lib.filter { $0.kind == .suffix }.count, 30)
    }

    func testWordLookupFindsTheAffixInEveryWord() throws {
        let c = try ContentTests.bundle()
        let lib = AffixLibrary.entries(c)
        let inPrefix = try XCTUnwrap(lib.first { $0.id == "prefix:in" })
        XCTAssertTrue(inPrefix.wordIds.contains("inspect"))
        XCTAssertGreaterThanOrEqual(inPrefix.meanings.count, 2) // 向内 and 不
        for e in lib {
            for id in e.wordIds {
                let w = try XCTUnwrap(c.word(id))
                XCTAssertTrue(w.morphemes.contains { $0.kind == e.kind && $0.text == e.text }, "\(e.id) \(id)")
            }
        }
        // Every prefix/suffix used by a word is reachable from the library.
        let ids = Set(lib.map(\.id))
        for w in c.words {
            for m in w.morphemes where m.kind == .prefix || m.kind == .suffix {
                XCTAssertTrue(ids.contains("\(m.kind.rawValue):\(m.text)"), "\(w.id) \(m.text)")
            }
        }
        let inspect = try XCTUnwrap(c.word("inspect"))
        XCTAssertEqual(AffixLibrary.sense(of: inspect, kind: .prefix, text: "in"), "向内")
    }

    func testSuffixesCarryPartOfSpeech() throws {
        let lib = AffixLibrary.entries(try ContentTests.bundle())
        XCTAssertEqual(lib.first { $0.id == "suffix:ion" }?.pos, "n.")
        XCTAssertEqual(lib.first { $0.id == "suffix:ive" }?.pos, "adj.")
        XCTAssertTrue(lib.filter { $0.kind == .suffix }.allSatisfy { $0.pos != nil })
        XCTAssertTrue(lib.filter { $0.kind == .prefix }.allSatisfy { $0.pos == nil })
        XCTAssertEqual(lib.first { $0.id == "suffix:ion" }?.label, "-ion")
        XCTAssertEqual(lib.first { $0.id == "prefix:in" }?.label, "in-")
    }

    func testValidatorCatchesDuplicateAffix() throws {
        var c = try ContentTests.bundle()
        c.affixes.append(c.affixes[0])
        XCTAssertTrue(ContentValidator.problems(c).contains { $0.hasPrefix("duplicate affix") })
    }
}
