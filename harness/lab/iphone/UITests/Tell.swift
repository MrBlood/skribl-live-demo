import XCTest

struct TellSaid: Decodable { let at: String; let keys: Int; let top: Int; let high: Int; let up: Bool; let v: String; let told: String; let says: String; let zoom: Double; let errs: [String]; let trail: String; let box: [String: [Double]] }

/// "Describe it" (Dec 30), on Apple's own iPhone: the small place over the phone's own keyboard, from the Post sheet of the Pad, and from a post's own menu.
final class Tell: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"; lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"; lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"; lazy var mark = E["LAB_MARK"] ?? ""
  lazy var ids: [String: String] = Dictionary(uniqueKeysWithValues: (E["LAB_POSTS"] ?? "").split(separator: ",").map { let p = $0.split(separator: "="); return (String(p[0]), String(p[1])) })
  let bar = 62.0
  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> TellSaid? { try? JSONDecoder().decode(TellSaid.self, from: Data(raw().utf8)) }
  func open(_ path: String, _ box: String) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }; app.launch()
    until("the page, its " + box, 60) { $0.box[box] != nil }; rest(1.4); tell("open " + path)
  }
  @discardableResult func until(_ what: String, _ most: Double = 14, _ f: (TellSaid) -> Bool) -> TellSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + bar - Double(says()?.top ?? 0))) }
  func press(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) { guard let r = says()?.box[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(500)); return }; at(r[0] + r[2] * fx, r[1] + r[3] * fy).tap() }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func where_(_ w: String) { if let s = says() { tell(w + ": " + ["place", "head", "pic", "box", "ok", "line", "go"].compactMap { n in s.box[n].map { n + " " + $0.map { String(Int($0)) }.joined(separator: ",") } }.joined(separator: "  ") + " | keys \(s.keys) top \(s.top) of \(s.high) zoom \(s.zoom) caret \(s.up) says \(s.says) errs \(s.errs)") } }
  func keys(_ s: String) {
    let k = app.keyboards
    for c in s { if c == " " { k.keys["space"].firstMatch.tap(); continue }; let l = k.keys[String(c).lowercased()], u = k.keys[String(c).uppercased()]; if l.exists { l.firstMatch.tap() } else if u.exists { u.firstMatch.tap() } }
  }
  /// The place over the keyboard: all of it in what can be seen, its foot on the keys, nothing under them.
  func over(_ w: String, _ was: [Double]?) {
    guard let s = says(), let p = s.box["place"], let b = s.box["box"], let d = s.box["ok"], let h = s.box["head"], let pic = s.box["pic"] else { tell("NOT  " + w + ": not there " + raw().prefix(400)); return }
    let seen = Double(s.top), foot = Double(s.top + s.high - s.keys)
    expect(s.keys > 200 && s.up && d[1] + d[3] <= foot + 1 && p[1] >= seen - 1 && h[1] >= seen && b[1] + b[3] <= d[1], w + ": whole over the keys (they begin at \(foot); Done ends at \(d[1] + d[3]), the place begins at \(p[1]))")
    expect(foot - (d[1] + d[3]) < 40, w + ": and close on them, \(foot - (d[1] + d[3]))px")
    if let q = was { expect(abs(q[2] - pic[2]) < 1 && abs(q[3] - pic[3]) < 1, w + ": the drawing is the size it was, \(q[2]) by \(q[3]), \(pic[2]) by \(pic[3])") }
    expect(s.zoom == 1, w + ": the page is not magnified, \(s.zoom)")
  }
  func test1Sheet() {
    open("/skribl-pad", "post"); if let r = says()?.box["paper"] {
      for (a, b, c, d) in [(0.25, 0.7, 0.45, 0.3), (0.45, 0.3, 0.7, 0.72), (0.3, 0.55, 0.62, 0.55)] { at(r[0] + r[2] * a, r[1] + r[3] * b).press(forDuration: 0.05, thenDragTo: at(r[0] + r[2] * c, r[1] + r[3] * d)); rest(0.3) } }
    rest(0.5); press("done"); rest(1.4); press("post"); until("the sheet") { $0.box["line"] != nil && $0.box["go"] != nil }; rest(1.4); shot("a1-sheet"); where_("the sheet")
    press("line"); until("the keyboard") { $0.keys > 200 && $0.box["place"] != nil }; let early = says()?.box["pic"]; rest(1.6); shot("a2-keys"); where_("over the keys"); over("opened", early); tell("what moved: " + (says()?.trail ?? ""))
    keys("a cat sitting up straight"); rest(0.7); shot("a3-typed"); where_("typed"); tell("in the box: “\(says()?.v ?? "")”; kept: “\(says()?.told ?? "")”"); over("typed", early); expect(says()?.told == says()?.v.trimmingCharacters(in: .whitespaces) && (says()?.told.count ?? 0) > 10, "what is typed is the drawing's as it is typed")
    if app.keyboards.buttons["Done"].exists || app.toolbars.buttons["Done"].exists { tell("(the keyboard has a Done of its own)") }
    press("ok"); until("the sheet again") { $0.box["place"] == nil && $0.keys < 60 }; rest(1.0); shot("a4-after"); where_("after"); expect(says()?.says == "Described", "the button says \(says()?.says ?? "")"); tell("what moved: " + (says()?.trail ?? ""))
    press("line"); until("the keyboard again") { $0.keys > 200 && $0.box["place"] != nil }; rest(1.4); shot("a5-again"); over("opened again", early)
    if let r = says()?.box["place"] { at(200, r[1] - 60).tap() }; until("gone by a tap on the dim") { $0.box["place"] == nil }; rest(0.8); expect(says()?.box["go"] != nil, "a tap on the dim leaves the sheet up"); tell("errs \(says()?.errs ?? [])")
  }
  func test2Dots() {
    open("/p/" + (ids["juno"] ?? ""), "dots"); press("dots"); until("the menu") { $0.box["describe"] != nil }; rest(1.0); shot("b1-menu")
    press("describe"); until("the keyboard") { $0.keys > 200 && $0.box["place"] != nil }; let early = says()?.box["pic"]; rest(1.8); shot("b2-keys"); where_("over the keys, on a post"); over("opened, on a post", early); tell("what moved: " + (says()?.trail ?? ""))
    keys("a small moon"); rest(0.7); shot("b3-typed"); over("typed, on a post", early); press("ok"); until("said by the player", 14) { $0.told.lowercased().contains("small moon") }; rest(0.8); shot("b4-after"); tell("the player says: “\(says()?.told ?? "")”"); tell("errs \(says()?.errs ?? [])")
  }
}
