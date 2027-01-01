import XCTest

struct PaperSaid: Decodable { let here: Bool; let side: String; let grows: Int; let text: String; let tall: Double; let wide: Double; let top: Double; let tops: [Double]; let name: String; let view: Int; let slip: Double; let edge: [Double]; let lines: [Double]; let scroll: Int; let focus: Bool; let over: Int; let errs: [String] }

/// A Bloob's paper, as tall as its words (Dec 31), on Apple's own iPhone: written on with its own keys, and its lower edge pulled by a finger while they are up.
final class Paper: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"; lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"; lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"; lazy var mark = E["LAB_MARK"] ?? ""
  let bar = 62.0
  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> PaperSaid? { try? JSONDecoder().decode(PaperSaid.self, from: Data(raw().utf8)) }
  @discardableResult func until(_ what: String, _ most: Double = 20, _ f: (PaperSaid) -> Bool) -> PaperSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func open(_ path: String) { app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; app.launch(); until("the words' side", 90) { $0.here && $0.side == "bloob" }; rest(0.8) }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + bar)) }
  func pull(_ by: Double, _ v: CGFloat = 150, hold: Double = 0.5) { guard let e = says()?.edge, e.count == 2 else { tell("NOT  no edge to pull"); return }; at(e[0], e[1]).press(forDuration: 0.1, thenDragTo: at(e[0], e[1] + by), withVelocity: XCUIGestureVelocity(v), thenHoldForDuration: hold) }
  func test1Written() {
    open("/skribl-pad?side=bloob&fresh"); let a = says(); shot("a1-open")
    expect(abs((a?.tall ?? 0) - 256) <= 6 && a?.grows == 1 && a?.edge.count == 2 && a?.scroll == 0, "it opens short, with an edge to pull: \(a?.tall ?? -1) tall, \(a?.wide ?? -1) wide, \(a?.top ?? -1) from the top")
    at(201, (a?.top ?? 72) + 120).tap(); let k = until("its keys") { $0.focus && $0.view < 620 }; rest(1.2); let b = says(); shot("a2-keys")
    expect(b?.top == a?.top && b?.tall == a?.tall && b?.scroll == 0 && b?.slip == 0, "the keys come up and the paper does not move: \(b?.top ?? -1), \(b?.view ?? -1) of the page left over them (\(k?.view ?? -1))")
    app.typeText("The hill remembers\neveryone who sat on it\nand watched the moon."); rest(0.8); shot("a3-three"); var s = says(); expect(s?.tall == a?.tall && s?.over ?? 9 <= 1, "three lines fit it as it is: \(s?.tall ?? -1)")
    app.typeText("\nIt keeps the grass down\nwhere they were.\nLeave a light on."); rest(0.9); s = says(); shot("a4-six")
    expect((s?.tall ?? 0) > (a?.tall ?? 0) + 40 && s?.top == a?.top, "six make it taller, and its top has not moved: \(s?.tall ?? -1), \(s?.top ?? -1), every top it has had \(s?.tops ?? [])")
  }
  func test2Pulled() {
    open("/skribl-pad?side=bloob&fresh"); at(201, 190).tap(); until("its keys") { $0.focus && $0.view < 620 }; rest(0.8); app.typeText("The hill remembers\neveryone who sat on it\nand watched the moon."); rest(0.8); let a = says(); shot("b1-before")
    // With the keys up: a finger on the edge, and down.
    pull(90); rest(1.2); var s = says(); shot("b2-pulled")
    expect(s?.focus == false && (s?.view ?? 0) > 700, "pulled, the keys go: \(s?.view ?? -1)"); expect(abs((s?.tall ?? 0) - ((a?.tall ?? 0) + 90)) <= 12 && s?.top == a?.top && (s?.grows ?? 0) > 1, "...and the edge is where the finger left it, its top where it was: \(a?.tall ?? -1) to \(s?.tall ?? -1), \(s?.top ?? -1), \(s?.grows ?? -1)")
    let mid = s.map { ($0.lines.first ?? 0) + (($0.lines.last ?? 0) - ($0.lines.first ?? 0)) / 2 - $0.top - $0.tall / 2 } ?? 99; expect(abs(mid) <= 6, "...the words in its middle, \(mid) off")
    // As far as a shape, and a little past it: it rests there.
    let to = (s?.wide ?? 378) - (s?.tall ?? 0) + 4; pull(to, 120, hold: 1.4); rest(0.8); s = says(); shot("b3-square"); expect(abs((s?.tall ?? 0) - (s?.wide ?? 1)) <= 1.5 && s?.grows == 0, "at a square it rests, and is one: \(s?.wide ?? -1) by \(s?.tall ?? -1)")
    pull(-500, 400); rest(0.9); s = says(); shot("b4-up"); expect(s?.over ?? 9 <= 1 && (s?.tall ?? 999) < 256 && s?.text.hasPrefix("The hill") == true, "pushed up it stops at its words: \(s?.tall ?? -1), \(s?.over ?? -1) hidden"); expect((s?.errs ?? ["?"]).isEmpty, "no errors: \(s?.errs ?? [])")
    // And put away and opened again it is as it was.
    let was = s; rest(2); XCUIDevice.shared.press(.home); rest(1.2); open("/skribl-pad?side=bloob"); s = says(); shot("b5-again"); expect(abs((s?.tall ?? 0) - (was?.tall ?? -9)) <= 1 && s?.text == was?.text && s?.grows == was?.grows, "opened again it is as it was: \(s?.tall ?? -1), \(s?.grows ?? -1)")
  }
}
