import XCTest

struct PaperSaid: Decodable {
  var here = false, side = "", grows = -1, text = "", tall = -1.0, wide = -1.0, top = -1.0, tops: [Double] = [], name = "", view = 0, slip = -1.0, edge: [Double] = [], lines: [Double] = [], scroll = -1, tools = -1.0, focus = false, over = 99, errs: [String] = ["nothing said"]
}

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
  func says() -> PaperSaid { (try? JSONDecoder().decode(PaperSaid.self, from: Data(raw().utf8))) ?? PaperSaid() }
  @discardableResult func until(_ what: String, _ most: Double = 20, _ f: (PaperSaid) -> Bool) -> PaperSaid {
    let t = Date(); while Date().timeIntervalSince(t) < most { let s = says(); if f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func open(_ path: String) { app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; app.launch(); let s = until("the words' side", 90) { $0.here && $0.side == "bloob" }
    // (And on the glass: the page says it is there while Blooby's opening is still over it, and a finger then touches that.)
    let t = Date(); while Date().timeIntervalSince(t) < 40 { if cream(s.top) { break }; rest(0.2) }
    tell("on the glass \(String(format: "%.1f", Date().timeIntervalSince(t))) s after the page said so"); rest(0.6) }
  /// The paper's own color, near its top edge, on the glass itself.
  func cream(_ top: Double) -> Bool {
    guard let g = XCUIScreen.main.screenshot().image.cgImage else { return false }
    let k = Double(g.width) / 402, x = Int(201 * k), y = Int((top + 14 + bar) * k); guard let cut = g.cropping(to: CGRect(x: x, y: y, width: 1, height: 1)) else { return false }
    var d = [UInt8](repeating: 0, count: 4); let c = CGContext(data: &d, width: 1, height: 1, bitsPerComponent: 8, bytesPerRow: 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    c.draw(cut, in: CGRect(x: 0, y: 0, width: 1, height: 1)); let r = abs(Int(d[0]) - 246), e = abs(Int(d[1]) - 242), u = abs(Int(d[2]) - 234); return r < 9 && e < 9 && u < 9
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + bar)) }
  func pull(_ by: Double, _ v: CGFloat = 150, hold: Double = 0.5) { let e = says().edge; if e.count != 2 { tell("NOT  no edge to pull"); return }; at(e[0], e[1]).press(forDuration: 0.1, thenDragTo: at(e[0], e[1] + by), withVelocity: XCUIGestureVelocity(v), thenHoldForDuration: hold) }
  func near(_ a: Double, _ b: Double, _ by: Double) -> Bool { let d: Double = a - b; return abs(d) <= by }
  func test1Written() {
    open("/skribl-pad?side=bloob&fresh"); let a = says(); shot("a1-open")
    let short: Bool = near(a.tall, 256, 6), own: Bool = a.grows == 1 && a.edge.count == 2 && a.scroll == 0
    expect(short && own, "it opens short, with an edge to pull: \(a.tall) tall, \(a.wide) wide, \(a.top) from the top")
    at(201, a.top + 120).tap(); let k = until("its keys") { $0.focus && $0.view < 620 }; rest(1.2); let b = says(); shot("a2-keys")
    let put: Bool = b.top == a.top && b.tall == a.tall, still: Bool = b.scroll == 0 && b.slip == 0
    expect(put && still, "the keys come up and the paper does not move: \(b.top), \(b.view) of the page left over them (\(k.view))")
    app.typeText("The hill remembers\neveryone who sat on it\nand watched the moon."); rest(0.8); shot("a3-three"); var s = says(); let fits: Bool = s.tall == a.tall && s.over <= 1; expect(fits, "three lines fit it as it is: \(s.tall)")
    app.typeText("\nIt keeps the grass down\nwhere they were.\nLeave a light on."); rest(0.9); s = says(); shot("a4-six")
    let grew: Bool = s.tall > a.tall + 40, same: Bool = s.top == a.top
    expect(grew && same, "six make it taller, and its top has not moved: \(s.tall), \(s.top), every top it has had \(s.tops)")
    // The line being written is over the tools, and its caret is there (it comes and goes: four looks at it).
    for n in 1...4 { shot("a5-caret\(n)"); rest(0.17) }
    app.typeText("\nI am nearly home.\nThe kettle is on\nand so is the moon."); rest(0.9); s = says(); shot("a6-nine"); let low: Double = s.lines.last ?? 999, over: Bool = low < s.tools && s.tools < 420
    expect(over, "nine lines: the last stands at \(low), over the tools at \(s.tools), the paper \(s.tall) tall"); expect(s.top == a.top && s.scroll == 0 && s.slip == 0, "...and nothing has slid: \(s.top), \(s.scroll), \(s.slip)")
  }
  func test2Pulled() {
    open("/skribl-pad?side=bloob&fresh"); at(201, 190).tap(); until("its keys") { $0.focus && $0.view < 620 }; rest(0.8); app.typeText("The hill remembers\neveryone who sat on it\nand watched the moon."); rest(0.8); let a = says(); shot("b1-before")
    // With the keys up: a finger on the edge, and down.
    pull(90); rest(1.2); var s = says(); shot("b2-pulled")
    let gone: Bool = !s.focus && s.view > 700; expect(gone, "pulled, the keys go: \(s.view)")
    let left: Bool = near(s.tall, a.tall + 90, 12), held: Bool = s.top == a.top && s.grows > 1
    expect(left && held, "...and the edge is where the finger left it, its top where it was: \(a.tall) to \(s.tall), \(s.top), \(s.grows)")
    let one: Double = s.lines.first ?? 0, two: Double = s.lines.last ?? 0, middle: Double = (one + two) / 2, off: Double = middle - s.top - s.tall / 2
    expect(abs(off) <= 6, "...the words in its middle, \(off) off")
    // As far as a shape, and a little past it: it rests there.
    let to: Double = s.wide - s.tall + 4; pull(to, 120, hold: 1.4); rest(0.8); s = says(); shot("b3-square")
    let square: Bool = near(s.tall, s.wide, 1.5) && s.grows == 0; expect(square, "at a square it rests, and is one: \(s.wide) by \(s.tall)")
    pull(-500, 400); rest(0.9); s = says(); shot("b4-up")
    let least: Bool = s.over <= 1 && s.tall < 256, words: Bool = s.text.hasPrefix("The hill"); expect(least && words, "pushed up it stops at its words: \(s.tall), \(s.over) hidden"); expect(s.errs.isEmpty, "no errors: \(s.errs)")
    // And put away and opened again it is as it was.
    let was = s; rest(2); XCUIDevice.shared.press(.home); rest(1.2); open("/skribl-pad?side=bloob"); s = says(); shot("b5-again")
    let high: Bool = near(s.tall, was.tall, 1), kept: Bool = s.text == was.text && s.grows == was.grows; expect(high && kept, "opened again it is as it was: \(s.tall), \(s.grows)")
  }
}
