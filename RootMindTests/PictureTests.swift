import XCTest
import UIKit
import RootCore
@testable import RootMind

/// 画面记忆 (1.0.2): the bundled Pictures folder, its manifests and how cards pick a picture.
@MainActor
final class PictureTests: XCTestCase {
    static let content = AppModelTests.prepared.content
    let pics = PictureLibrary(bundle: .main)

    func testPicturesFolderIsBundledAsFolderReference() throws {
        let base = try XCTUnwrap(pics.baseURL, "Pictures folder missing from the app bundle")
        var isDir: ObjCBool = false
        XCTAssertTrue(FileManager.default.fileExists(atPath: base.appendingPathComponent("roots").path, isDirectory: &isDir))
        XCTAssertTrue(isDir.boolValue, "Pictures/roots must keep its folder (no flattened resources)")
        XCTAssertTrue(FileManager.default.fileExists(atPath: base.appendingPathComponent("roots-manifest.json").path))
    }

    func testEveryManifestFileExistsAndDecodes() throws {
        XCTAssertFalse(pics.roots.isEmpty)
        var files = pics.roots.map(\.file)
        files += pics.words.values.compactMap(\.file)
        for f in Set(files) {
            let url = try XCTUnwrap(pics.url(f))
            XCTAssertTrue(FileManager.default.fileExists(atPath: url.path), "missing \(f)")
            let img = UIImage(contentsOfFile: url.path)
            XCTAssertNotNil(img, "cannot decode \(f)")
            if let img { XCTAssertGreaterThanOrEqual(min(img.size.width, img.size.height) * img.scale, 300, f) }
        }
        print("RootMind pictures: \(pics.roots.count) root, \(pics.words.values.filter { $0.file != nil }.count) word pictures, "
              + "\(pics.words.values.filter { $0.chain != nil }.count) chains, words manifest \(pics.hasWordsManifest ? "present" : "absent")")
    }

    /// Every root occurrence in the content — including both senses of the duplicated id `pot` — has its own picture.
    func testEveryContentRootHasAPicture() {
        let roots = Self.content.roots
        XCTAssertEqual(pics.roots.count, roots.count, "one picture per root occurrence, in content order")
        for (i, r) in roots.enumerated() {
            let p = pics.rootPicture(for: r)
            XCTAssertNotNil(p, "no picture for root \(r.id)")
            XCTAssertEqual(p?.meaning, r.meaning, "\(r.id): picture is for another sense")
            if i < pics.roots.count { XCTAssertEqual(pics.roots[i].id, r.id, "manifest order differs at \(i)") }
        }
        let pots = roots.filter { $0.id == "pot" }
        XCTAssertEqual(Set(pots.compactMap { pics.rootPicture(for: $0)?.file }).count, pots.count)
    }

    func testDuplicateRootPotPicksSenseByMorpheme() {
        let words = Dictionary(Self.content.allWords.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        if let w = words["potential"] { XCTAssertEqual(pics.mainRootPicture(for: w)?.file, "roots/pot-power.webp") }
        if let w = words["pottery"] { XCTAssertEqual(pics.mainRootPicture(for: w)?.file, "roots/pot-drink.webp") }
    }

    func testCardPictureRules() {
        let words = Dictionary(Self.content.allWords.map { ($0.id, $0) }, uniquingKeysWith: { a, _ in a })
        // Every root word gets at least its root picture.
        for w in Self.content.words { XCTAssertNotNil(pics.cardPicture(for: w), "\(w.id) has no picture") }
        // A rootless word shows a picture only when it has a word picture of its own.
        for w in Self.content.looseWords {
            XCTAssertEqual(pics.cardPicture(for: w)?.file, pics.words[w.id]?.file, w.id)
        }
        // A word picture wins over the root picture.
        for (id, wp) in pics.words {
            guard let f = wp.file, let w = words[id] else { continue }
            XCTAssertEqual(pics.cardPicture(for: w)?.file, f)
        }
        if let aspect = words["aspect"], pics.words["aspect"]?.file == nil {
            XCTAssertEqual(pics.cardPicture(for: aspect)?.file, "roots/spect.webp")
        }
    }

    func testWordsManifestReferencesExistingWords() {
        guard pics.hasWordsManifest else { return }  // optional until the word pictures land
        let ids = Set(Self.content.allWords.map(\.id))
        for id in pics.words.keys { XCTAssertTrue(ids.contains(id), "words-manifest: unknown word \(id)") }
        for w in pics.words.values {
            if let c = w.chain { XCTAssertFalse(c.trimmingCharacters(in: .whitespaces).isEmpty, w.id) }
        }
    }

    func testImageCacheReturnsSameImage() throws {
        let f = try XCTUnwrap(pics.roots.first?.file)
        let a = pics.image(f), b = pics.image(f)
        XCTAssertNotNil(a)
        XCTAssertTrue(a === b, "second load should come from the cache")
        XCTAssertTrue(pics.cachedImage(f) === a)
    }
}
