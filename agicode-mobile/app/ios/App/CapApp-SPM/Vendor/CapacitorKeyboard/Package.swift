// swift-tools-version: 5.9

import PackageDescription

let package = Package(
    name: "CapacitorKeyboard",
    platforms: [.iOS(.v16)],
    products: [
        .library(
            name: "CapacitorKeyboard",
            targets: ["KeyboardPlugin"])
    ],
    dependencies: [
        .package(name: "capacitor-ios", path: "../capacitor-ios")
    ],
    targets: [
        .target(
            name: "KeyboardPlugin",
            dependencies: [
                .product(name: "Capacitor", package: "capacitor-ios")
            ],
            path: "ios/Sources/KeyboardPlugin",
            publicHeadersPath: "include"),
        .testTarget(
            name: "KeyboardPluginTests",
            dependencies: ["KeyboardPlugin"],
            path: "ios/Tests/KeyboardPluginTests")
    ]
)
