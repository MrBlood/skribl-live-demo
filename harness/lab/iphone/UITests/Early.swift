import XCTest

struct EarlySaid: Decodable { let paper: Bool; let pen: Bool; let early: Bool; let sheet: Bool; let lines: [Int]; let now: Int; let step: Double; let span: [Double]; let color: String; let rec: Bool; let words: Double; let errs: [String]; let zoom: Double; let scroll: Int; let kept: String; let box: [String: [Double]] }

/// The pen is there as soon as the paper is (Dec 31), on Apple's own iPhone: a finger draws while the editor's own file is held back by the server (harness/lab/early/held.py), and the file is let go.
final class Early: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"; lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"; lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"; lazy var mark = E["LAB_MARK"] ?? ""
  let bar = 62.0
  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func gate(_ w: String) { let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: URL(string: site + "/__lab/" + w)!) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 5); tell("the file is " + w) }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> EarlySaid? { try? JSONDecoder().decode(EarlySaid.self, from: Data(raw().utf8)) }
  @discardableResult func until(_ what: String, _ most: Double = 20, _ f: (EarlySaid) -> Bool) -> EarlySaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  /// What is on the glass itself, at a share of the paper: a page can say it has painted and the screen still be blank.
  func glass(_ x: Double, _ y: Double, _ b: [Double]) -> [Int] {
    guard let g = XCUIScreen.main.screenshot().image.cgImage else { return [] }
    let k = Double(g.width) / 402, px = Int((b[0] + b[2] * x) * k), py = Int((b[1] + b[3] * y + bar) * k); guard let cut = g.cropping(to: CGRect(x: px, y: py, width: 1, height: 1)) else { return [] }
    var d = [UInt8](repeating: 0, count: 4); let c = CGContext(data: &d, width: 1, height: 1, bitsPerComponent: 8, bytesPerRow: 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    c.draw(cut, in: CGRect(x: 0, y: 0, width: 1, height: 1)); return [Int(d[0]), Int(d[1]), Int(d[2])]
  }
  func open(_ path: String, held: Bool = true) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; let t0 = Date(); app.launch(); let t1 = Date()
    let s = until("the paper", 90) { $0.paper }, t2 = Date(); var seen: [Int] = []; let b = s?.box["paper"] ?? [18, 72, 366, 650]
    while Date().timeIntervalSince(t2) < 60 { seen = glass(0.5, 0.06, b); if seen.count == 3 && abs(seen[0] - 246) < 9 && abs(seen[1] - 242) < 9 && abs(seen[2] - 234) < 9 { break }; rest(0.1) }
    let t3 = Date(), z = says(); func f(_ a: Date, _ b: Date) -> String { String(format: "%.1f", b.timeIntervalSince(a)) }
    tell("\(path), its file \(held ? "held" : "there"): the app up after \(f(t0, t1)) s, the page says it has its paper \(f(t1, t2)) s after that, and it is on the glass \(f(t2, t3)) s later (\(seen)), its pen \(z?.pen == true ? "there" : "not there")")
    if held { expect(z?.pen == false && z?.early == true, "the paper is there and its pen is not: pen \(z?.pen ?? true), early \(z?.early ?? false)") }
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { let r = says()?.box["paper"] ?? [13, 73, 376, 660]; return app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: r[0] + r[2] * x, dy: r[1] + r[3] * y + bar)) }
  func line(_ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ v: CGFloat = 420) { at(x0, y0).press(forDuration: 0.03, thenDragTo: at(x1, y1), withVelocity: XCUIGestureVelocity(v), thenHoldForDuration: 0.02) }
  func drawn(_ n: String, _ path: String, _ color: String) {
    gate("shut"); open(path + "?fresh"); shot(n + "1-open")
    line(0.2, 0.42, 0.5, 0.22); line(0.5, 0.22, 0.8, 0.42); line(0.2, 0.42, 0.8, 0.42); rest(0.5)
    var s = says(); expect(s?.sheet == true && s?.pen == false && (s?.words ?? 1) < 0.05 && s?.zoom == 1 && s?.scroll == 0, "three lines with a finger, its pen not there: they show, the words are gone, nothing zoomed or scrolled (words \(s?.words ?? -1), zoom \(s?.zoom ?? -1), scroll \(s?.scroll ?? -1))"); shot(n + "2-early")
    // ...and one still under the finger as the pen comes: slow, and the file let go a second and a half into it.
    let a = at(0.15, 0.62), z = at(0.85, 0.72)
    DispatchQueue.global().asyncAfter(deadline: .now() + 1.5) { URLSession.shared.dataTask(with: URL(string: self.site + "/__lab/go")!) { _, _, _ in }.resume() }
    a.press(forDuration: 0.05, thenDragTo: z, withVelocity: 34, thenHoldForDuration: 0.3)
    s = until("its pen") { $0.pen && $0.lines.count >= 4 }; rest(0.6); s = says()
    expect(s?.lines.count == 4 && s?.sheet == false, "its pen has four lines, and nothing of the early one is left: \(s?.lines ?? [])"); expect((s?.step ?? 999) < 60 && (s?.lines.last ?? 0) > 60, "the one under the finger as it came is one line with no gap: \(s?.lines.last ?? 0) points, the longest step \(s?.step ?? -1)")
    let t = s?.span ?? []; expect(t.count == 8 && zip(t, t.dropFirst()).allSatisfy { $0 <= $1 } && t[7] - t[6] > 4000, "at their own times, one after another: \(t)"); expect(s?.color == color && (s?.errs ?? ["?"]).isEmpty, "in the pen's colour (\(s?.color ?? "")), no errors: \(s?.errs ?? [])"); rest(3); shot(n + "3-after"); rest(4); shot(n + "4-later")
  }
  /// How long the glass is behind what the page says, with nothing held back: the phone's own doing, or the held file's.
  func test0Free() { gate("go"); open("/skribl-pad?fresh", held: false); open("/skribl-pad?fresh", held: false); open("/flip?fresh", held: false); gate("shut"); open("/skribl-pad?fresh"); open("/flip?fresh") }
  func test1Pad() { drawn("a", "/skribl-pad", "#7c5cff") }
  func test2Flip() { drawn("b", "/flip", "#7c5cff") }
  /// The app put away before its pen has come, and opened again with it still not there.
  func test3Gone() {
    gate("shut"); open("/skribl-pad?fresh"); let s0 = says(); tell("as it opens: lines \(s0?.lines ?? []), kept \(s0?.kept ?? "")")
    line(0.2, 0.3, 0.8, 0.3); line(0.2, 0.5, 0.8, 0.5); rest(0.3); XCUIDevice.shared.press(.home); rest(1.5); app.terminate(); rest(0.6)
    open("/skribl-pad?gone=2"); rest(0.5); var s = says(); expect(s?.sheet == true && s?.pen == false, "put away and opened again, its pen not there: what was drawn is on the paper"); shot("c1-again")
    gate("go"); s = until("its pen") { $0.pen && $0.lines.count >= 2 }; rest(0.4); s = says(); expect(s?.lines.count == 2 && s?.kept == "", "and its pen has both: \(s?.lines ?? []), nothing left behind (\(s?.kept ?? "?"))"); shot("c2-pen")
  }
}
