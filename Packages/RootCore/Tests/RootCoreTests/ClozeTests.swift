import XCTest
@testable import RootCore

final class ClozeTests: XCTestCase {
    let text = "Plants turn sunlight into chemical energy. This process happens mainly in chloroplasts, which contain a green pigment called chlorophyll."

    func testFirstSentenceIntactAndEverySecondWordHalved() {
        let t = ClozeGenerator.make(text, vocab: ["process", "contain"])
        guard case .text(let head) = t.first else { return XCTFail() }
        XCTAssertEqual(head, "Plants turn sunlight into chemical energy.")
        let b = ClozeGenerator.blanks(t)
        // Eligible words: This process happens mainly in chloroplasts which contain green pigment called chlorophyll ("a" skipped)
        XCTAssertEqual(b.map(\.word), ["process", "mainly", "chloroplasts", "contain", "pigment", "chlorophyll"])
        XCTAssertEqual(b[0].shown, "pro")
        XCTAssertEqual(b[0].answer, "cess")
        XCTAssertEqual(b[1].shown, "mai")
        XCTAssertEqual(b[0].lemma, "process")
        XCTAssertEqual(b[3].lemma, "contain")
        XCTAssertNil(b[1].lemma)
    }

    func testRoundTripTextIsPreserved() {
        let t = ClozeGenerator.make(text)
        let rebuilt = t.map { tok -> String in
            switch tok {
            case .text(let s): return s
            case .blank(let b): return b.shown + b.answer
            }
        }.joined()
        XCTAssertEqual(rebuilt, text)
    }

    func testScoringIsCaseInsensitive() {
        let t = ClozeGenerator.make(text)
        let b = ClozeGenerator.blanks(t)
        var answers: [Int: String] = [:]
        for blank in b { answers[blank.id] = blank.answer.uppercased() }
        answers[b[1].id] = "xx"
        XCTAssertEqual(ClozeGenerator.score(t, answers: answers), b.count - 1)
    }

    func testMaxBlanksAndProperNouns() {
        let long = "Intro sentence here. " + Array(repeating: "alpha beta", count: 20).joined(separator: " ") + " in China today."
        let b = ClozeGenerator.blanks(ClozeGenerator.make(long, maxBlanks: 10))
        XCTAssertEqual(b.count, 10)
        XCTAssertFalse(ClozeGenerator.blanks(ClozeGenerator.make("One. We met in China and Paris.")).contains { $0.word == "China" })
    }

    func testLemmatizer() {
        let v: Set<String> = ["produce", "modify", "erupt", "infect"]
        XCTAssertEqual(Lemmatizer.lemma("produces", in: v), "produce")
        XCTAssertEqual(Lemmatizer.lemma("produced", in: v), "produce")
        XCTAssertEqual(Lemmatizer.lemma("modified", in: v), "modify")
        XCTAssertEqual(Lemmatizer.lemma("Erupts", in: v), "erupt")
        XCTAssertEqual(Lemmatizer.lemma("infecting", in: v), "infect")
        XCTAssertNil(Lemmatizer.lemma("is", in: v))
    }
}
