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
  let words = "A cat sitting up very straight, looking sideways, as if she hasn\u{2019}t noticed you. Purple eyes, pink ears, three whiskers each side."
  /// The cat on the Pad, its Post sheet, and the small place over the phone's own keyboard, written in. `b`: the other way drawn.
  func sheet(_ n: String, _ b: Bool) {
    open("/skribl-pad?cat" + (b ? "&b" : ""), "post"); until("the cat", 30) { $0.at == "/skribl-pad" }; rest(1.2)
    press("post"); until("the sheet") { $0.box["line"] != nil && $0.box["go"] != nil }; rest(1.6); if !b { shot(n + "1-sheet"); where_("the sheet") }
    press("line"); until("the keyboard") { $0.keys > 200 && $0.box["place"] != nil }; let early = says()?.box["pic"]; rest(1.8); shot(n + "2-keys"); where_("over the keys"); over("opened", early); tell("what moved: " + (says()?.trail ?? ""))
    app.typeText(words); rest(1.4); shot(n + "3-typed"); where_("typed"); tell("in the box: “\(says()?.v ?? "")”"); over("typed", early); expect(says()?.told == says()?.v.trimmingCharacters(in: .whitespaces) && (says()?.told.count ?? 0) > 40, "what is typed is the drawing's as it is typed")
    press("ok"); until("the sheet again") { $0.box["place"] == nil && $0.keys < 60 }; rest(1.0); if !b { shot(n + "4-after") }; expect(says()?.says == "Described", "the button says \(says()?.says ?? "")"); tell("errs \(says()?.errs ?? [])")
  }
  func test1Sheet() { sheet("a", false); posted("b") }
  func test3Other() { sheet("c", true) }
  /// ...posted, and described from the post's own menu: its picture, its words with the caret after them, some more.
  func posted(_ n: String) {
    press("go"); until("the post", 40) { $0.at.hasPrefix("/p/") && $0.box["dots"] != nil && $0.told.contains("cat sitting") }; rest(3.0); shot(n + "0-post"); tell("its player: “\(says()?.told ?? "")”")
    press("dots"); rest(1.4); if says()?.box["describe"] == nil { tell("one press did not bring the menu; another"); press("dots") }
    until("the menu") { $0.box["describe"] != nil }; rest(1.0); shot(n + "1-menu")
    press("describe"); until("the keyboard") { $0.keys > 200 && $0.box["place"] != nil }; let early = says()?.box["pic"]; rest(1.8); shot(n + "2-keys"); where_("over the keys, on a post"); over("opened, on a post", early); tell("in the box: “\(says()?.v ?? "")”"); tell("what moved: " + (says()?.trail ?? ""))
    app.typeText(" One long tail."); rest(1.2); shot(n + "3-typed"); over("typed, on a post", early); press("ok"); until("said by the player", 14) { $0.told.contains("One long tail") }; rest(0.8); shot(n + "4-after"); tell("the player says: “\(says()?.told ?? "")”"); tell("errs \(says()?.errs ?? [])")
  }
  /// The Pad over a page of the site: the keyboard is that page's, and the frame is told nothing of it.
  func test2Frame() {
    open("/explore?frame", "post"); until("the cat", 40) { $0.at == "/explore" }; rest(1.2)
    press("post"); until("the sheet") { $0.box["line"] != nil && $0.box["go"] != nil }; rest(1.6); shot("d1-sheet"); where_("the sheet, over a page")
    press("line"); until("the keyboard") { $0.keys > 200 && $0.box["place"] != nil }; let early = says()?.box["pic"]; rest(1.8); shot("d2-keys"); where_("over the keys, over a page"); over("opened, over a page", early); tell("what moved: " + (says()?.trail ?? ""))
    app.typeText(words); rest(1.2); shot("d3-typed"); over("typed, over a page", early); press("ok"); until("the sheet again") { $0.box["place"] == nil && $0.keys < 60 }; rest(1.0); expect(says()?.says == "Described", "the button says \(says()?.says ?? "")"); tell("errs \(says()?.errs ?? [])")
  }
}
