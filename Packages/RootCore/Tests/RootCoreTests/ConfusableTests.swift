import XCTest
@testable import RootCore

final class ConfusableTests: XCTestCase {
    static let url = ContentTests.url.deletingLastPathComponent().appendingPathComponent("rootmind-confusables.json")
    static let cached: Result<ConfusableLibrary, Error> = Result { try ConfusableLibrary.decode(Data(contentsOf: url)) }
    static func lib() throws -> ConfusableLibrary { try cached.get() }

    func testBundledConfusablesAreValidAgainstTheWordBank() throws {
        let lib = try Self.lib()
        let content = try ContentTests.bundle()
        XCTAssertEqual(ConfusableValidator.problems(lib, content: content), [])
        XCTAssertGreaterThanOrEqual(lib.groups.count, 800)
        let index = ConfusableIndex(lib)
        XCTAssertGreaterThanOrEqual(index.coveredWordCount, 1700)
        XCTAssertTrue(lib.groups.contains { $0.words.contains { !$0.inBank } }) // outside partners kept as plain text
    }

    func testLookupOrdersTheWordFirstAndKeepsOutsidePartners() throws {
        let index = ConfusableIndex(try Self.lib())
        let gs = index.groups(for: "arouse")
        XCTAssertEqual(Set(gs.map(\.id)), ["arise_arouse_raise_rise", "arouse_rouse"])
        let big = try XCTUnwrap(gs.first { $0.id == "arise_arouse_raise_rise" })
        let ordered = big.ordered(for: "arouse")
        XCTAssertEqual(ordered.first?.word, "arouse")
        XCTAssertEqual(ordered.count, 4)
        XCTAssertEqual(ordered.filter { !$0.inBank }.map(\.word).sorted(), ["raise", "rise"])
        XCTAssertNotNil(ordered.first { $0.word == "arise" }?.example)
        XCTAssertFalse(big.mnemonic.isEmpty)
        // A word with no confusables: no section.
        let covered = Set(try Self.lib().wordToGroups.keys)
        let bare = try XCTUnwrap(try ContentTests.bundle().allWords.first { !covered.contains($0.id) })
        XCTAssertEqual(index.groups(for: bare.id), [])
        XCTAssertEqual(index.groups(for: "not-a-word"), [])
    }

    func testValidatorCatchesBrokenData() throws {
        let content = try ContentTests.bundle()
        let real = content.allWords[0].id
        // Outside partner claimed as in-bank, one-word group, empty note → each flagged.
        let bad = ConfusableLibrary(groups: [
            ConfusableGroup(id: "\(real)_zzqx", mnemonic: "m", words: [
                ConfusableWord(word: real, inBank: true, note: "a"), ConfusableWord(word: "zzqx", inBank: true, note: "")]),
            ConfusableGroup(id: real, mnemonic: "m", words: [ConfusableWord(word: real, inBank: true, note: "a")]),
        ])
        let p = ConfusableValidator.problems(bad, content: content)
        XCTAssertTrue(p.contains { $0.contains("zzqx inBank") }, "\(p)")
        XCTAssertTrue(p.contains { $0.contains("has no note") }, "\(p)")
        XCTAssertTrue(p.contains { $0.contains("bad word list") }, "\(p)")
        var drift = try Self.lib()
        drift.wordToGroups["arouse"] = ["arouse_rouse"]
        XCTAssertTrue(ConfusableValidator.problems(drift, content: content).contains("wordToGroups out of sync with groups"))
    }
}
