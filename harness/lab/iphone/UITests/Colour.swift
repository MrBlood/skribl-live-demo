import XCTest

/// What the rainbow in the pen's drawer opens on an iPhone today (Dec 31): Apple's own colour sheet, over the Pad.
final class Colour: XCTestCase {
  func test1Now() {
    let app = XCUIApplication(), E = ProcessInfo.processInfo.environment, out = E["LAB_OUT"] ?? "/tmp/lab", mark = E["LAB_MARK"] ?? ""
    func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
    func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); print("shot " + n + mark) }
    app.launchEnvironment["LAB_URL"] = "http://localhost:8765/now.html"; app.launch(); rest(4); shot("a1-pad")
    app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: 361, dy: 652 + 62)).tap(); rest(3.5); shot("a2-sheet")
    print("LAB buttons: " + app.buttons.allElementsBoundByIndex.map { $0.label }.joined(separator: ", "))
    var n = 3; for t in ["Spectrum", "Sliders"] { let b = app.buttons[t].firstMatch; if b.exists { b.tap(); rest(1.5); shot("a\(n)-" + t.lowercased()); n += 1 } }
  }
}
