// swift-tools-version:5.9
// RootCore — pure logic for OiOi 根记 RootMind (FSRS scheduling, dynamic daily quota, Complete-the-Words,
// content model + validation). No UIKit/SwiftUI/SwiftData so it builds and tests on Linux too.
import PackageDescription

let package = Package(
    name: "RootCore",
    platforms: [.iOS(.v17), .macOS(.v14)],
    products: [.library(name: "RootCore", targets: ["RootCore"])],
    targets: [
        .target(name: "RootCore"),
        .testTarget(name: "RootCoreTests", dependencies: ["RootCore"]),
    ]
)
