import XCTest

struct PadSaid: Decodable { let side: String; let moving: Bool; let v: String; let a: Int; let b: Int; let on: Bool; let up: Bool; let tray: Bool; let words: [Word]; let vis: [Double]; let scale: Double; let box: [String: [Double]]; let strokes: Int; let errs: [String]; let wide: Double }

/// The Bloob in the Pad, on Apple's own iPhone: the page is the server's own (harness/lab/pad/boot.sh), and what it says of itself comes from harness/lab/pad/say.js.
final class Pad: XCTestCase {
  var app = XCUIApplication()
  let out = ProcessInfo.processInfo.environment["LAB_OUT"] ?? "/tmp/lab", site = ProcessInfo.processInfo.environment["LAB_SITE"] ?? "http://localhost:5001", script = ProcessInfo.processInfo.environment["LAB_SCRIPT"] ?? "", mark = ProcessInfo.processInfo.environment["LAB_MARK"] ?? ""
  let top = 62.0

  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func says() -> PadSaid? { try? JSONDecoder().decode(PadSaid.self, from: Data(app.descendants(matching: .any)["says"].firstMatch.label.utf8)) }
  func open(_ q: String = "", again: Bool = false) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + "/skribl-pad" + (q.isEmpty ? "" : "?" + q); app.launchEnvironment["LAB_SCRIPT"] = script; app.launch()
    until("the tabs") { $0.box["tabs"] != nil }; rest(1.2); tell("open " + q)
  }
  @discardableResult func until(_ what: String, _ most: Double = 12, _ f: (PadSaid) -> Bool) -> PadSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + app.descendants(matching: .any)["says"].firstMatch.label.prefix(700)); return says()
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + top)) }
  func on(_ n: String) -> XCUICoordinate? { guard let r = says()?.box[n] else { tell("NOT  no box for " + n); return nil }; return at(r[0] + r[2] / 2, r[1] + r[3] / 2) }
  func press(_ n: String) { on(n)?.tap() }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func where_(_ w: String) { if let s = says() { tell(w + ": " + ["bar", "tabs", "paper", "tools", "blStyle", "blSize", "blInk"].compactMap { n in s.box[n].map { n + " " + $0.map { String(format: "%g", $0) }.joined(separator: ",") } }.joined(separator: "; ") + " | seen \(s.vis) scale \(s.scale) wide \(s.wide) \(s.side) on \(s.on) up \(s.up) tray \(s.tray) strokes \(s.strokes) errs \(s.errs)") } }
  func keys(_ s: String) {
    let k = app.keyboards
    for c in s {
      switch c {
      case " ": k.keys["space"].firstMatch.tap()
      case "\n": let r = k.buttons["Return"].exists ? k.buttons["Return"] : k.buttons["return"]; r.firstMatch.tap()
      default: let l = k.keys[String(c).lowercased()], u = k.keys[String(c).uppercased()]; if l.exists { l.firstMatch.tap() } else if u.exists { u.firstMatch.tap() }
      }
    }
  }
  func line(_ x: Double, _ y: Double, _ dx: Double, _ dy: Double) { guard let r = says()?.box["paper"] else { return }; at(r[0] + r[2] * x, r[1] + r[3] * y).press(forDuration: 0.05, thenDragTo: at(r[0] + r[2] * (x + dx), r[1] + r[3] * (y + dy))) }
  func check() { let b = app.buttons.matching(NSPredicate(format: "label CONTAINS[c] 'done' OR identifier CONTAINS[c] 'done' OR label CONTAINS[c] 'check'")).firstMatch; if b.exists { b.tap() } else { tell("no check button"); app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: 359, dy: 505)).tap() } }
  func turn(_ to: String) { press(to == "bloob" ? "bloob" : "pad"); until("the " + to + " side") { $0.side == to && !$0.moving } }

  func test1Write() {
    open("fresh"); where_("as it opens"); shot("a1-open")
    line(0.25, 0.4, 0.45, 0.12); rest(0.6); press("done"); rest(1.2); let n = says()?.strokes ?? -9; expect(n == 1, "a line drawn with a finger: \(n)"); shot("a2-drawn")
    turn("bloob"); rest(0.6); where_("the words' side"); shot("a3-bloob")
    if let r = says()?.box["paper"] { at(r[0] + r[2] / 2, r[1] + r[3] * 0.3).tap() }
    until("the keyboard") { $0.up }; rest(1.6); where_("typing"); shot("a4-keys")
    keys("she came with the house\nand sat down in the sun"); rest(0.8); tell("typed: " + (says()?.v ?? "")); shot("a5-typed")
    press("blStyleBtn"); until("the styles") { $0.tray }; rest(1.0); where_("styles"); shot("a6-styles"); tell("buttons: " + (says()?.box.keys.filter { $0.hasPrefix("b:") }.sorted().joined(separator: ", ") ?? ""))
    press("b:script"); rest(1.2); shot("a7-script")
    press("blSizeBtn"); until("the size") { $0.box["blSize"] != nil }; rest(1.0); where_("size"); shot("a8-size")
    press("blInkBtn"); until("the ink") { $0.box["blInk"] != nil }; rest(1.0); where_("ink"); shot("a9-ink")
    if let w = says()?.words.first(where: { $0.w == "house" }) { at(w.x + 4, w.y).tap() }
    until("the keyboard again") { $0.up }; rest(1.4); where_("typing again"); shot("a10-again"); let s = says(); expect(s?.on == true && s?.a == s?.b, "the caret at \(s?.a ?? -1) of \(s?.v ?? "")")
    check(); until("at rest") { !$0.up && !$0.on }; rest(1.2); where_("after the check"); shot("a11-rest")
    press("blUndoBtn"); rest(0.8); shot("a12-undone")
    turn("skribl"); rest(0.5); where_("the drawing again"); shot("a13-pad"); line(0.3, 0.6, 0.3, -0.1); rest(0.8); let m = says()?.strokes ?? -9; expect(m == 2, "and another line on it: \(m)")
  }
  func test2Back() {
    open(""); let s = says(); expect((s?.v ?? "").lowercased().contains("she came") || s?.side == "skribl", "come back to: \(s?.side ?? "") \(s?.strokes ?? -1) lines, \(s?.v ?? "nothing")")
    turn("bloob"); rest(1.0); let t = says(); expect((t?.v ?? "").lowercased().contains("she came"), "the words after the app was swiped away: " + (t?.v ?? "")); shot("b1-back")
    if let r = says()?.box["paper"] { at(r[0] + r[2] / 2, r[1] + r[3] * 0.8).tap() }; until("the keyboard") { $0.up }; rest(1.2); keys(" once"); rest(0.4); app.terminate(); rest(0.5)
    open("", again: true); let u = says(); expect(u?.side == "bloob", "swiped away half a second after a word, and it opens on the side it was left on: \(u?.side ?? "")"); expect((u?.v ?? "").hasSuffix("once"), "with the last word: " + (u?.v ?? "")); rest(0.6); shot("b2-back-again"); where_("back")
  }
  func test3Play() {
    open(""); if says()?.side != "bloob" { turn("bloob") }; rest(0.6); press("play"); rest(1.2); shot("c1-playing"); rest(2.0); shot("c2-playing"); tell("playing: " + (says()?.v ?? ""))
  }
  func test9Film() {
    open(""); if says()?.side != "skribl" { turn("skribl") }; rest(1.0); tell("film bloob"); turn("bloob"); rest(1.5); tell("film skribl"); turn("skribl"); rest(1.5)
  }
}
