import XCTest

struct NameSaid: Decodable { let place: String; let at: String; let side: String; let flying: Bool; let ink: Int; let title: String; let said: String; let y: Int; let scale: Double; let comes: String; let box: [String: [Double]]; let errs: [String]; let flights: String }

/// A maker's name in the corner of a drawing with words, on Apple's own iPhone: signed with a finger, touched on a post, in full screen, on Home by itself, on a link; and the way its words come, picked on the Post sheet.
final class Names: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"; lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"; lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"; lazy var mark = E["LAB_MARK"] ?? ""
  lazy var ids: [String: String] = Dictionary(uniqueKeysWithValues: (E["LAB_POSTS"] ?? "").split(separator: ",").map { let p = $0.split(separator: "="); return (String(p[0]), String(p[1])) })
  let top = 62.0

  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> NameSaid? { try? JSONDecoder().decode(NameSaid.self, from: Data(raw().utf8)) }
  func open(_ path: String, _ box: String) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }; app.launch()
    until("the page, its " + box, 60) { $0.box[box] != nil }; tell("open " + path)
  }
  @discardableResult func until(_ what: String, _ most: Double = 16, _ f: (NameSaid) -> Bool) -> NameSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.1) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + top)) }
  func on(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) -> XCUICoordinate? { guard let r = says()?.box[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(600)); return nil }; return at(r[0] + r[2] * fx, r[1] + r[3] * fy) }
  func press(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) { on(n, fx, fy)?.tap() }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func errs(_ w: String) { let s = says(); expect(s?.errs.isEmpty ?? false, w + ": nothing went wrong in the page \(s?.errs ?? ["nothing said"]); flights: \(s?.flights ?? "")") }
  // A straight stroke across the strip, as quick as a finger flicks where asked: from and to in parts of it.
  func stroke(_ a: (Double, Double), _ b: (Double, Double), _ quick: Bool = false) {
    guard let r = says()?.box["strip"] else { return tell("NOT  no strip") }
    let p = at(r[0] + r[2] * a.0, r[1] + r[3] * a.1), q = at(r[0] + r[2] * b.0, r[1] + r[3] * b.1)
    p.press(forDuration: 0.01, thenDragTo: q, withVelocity: quick ? .fast : .default, thenHoldForDuration: 0)
  }
  func sign(_ quick: Bool = true) {      // (a J, its hook, a line through it, and a flourish under it)
    stroke((0.22, 0.2), (0.22, 0.7)); stroke((0.22, 0.7), (0.12, 0.6)); stroke((0.32, 0.45), (0.5, 0.6)); stroke((0.14, 0.84), (0.72, 0.76), quick)
  }

  // The first of hers with words: asked on its own page, by itself; signed, and it goes to its corner.
  func test1First() {
    open("/p/" + (ids["juno"] ?? "") + "#sign", "strip"); rest(0.9); shot("a1-asked"); let a = says()
    sign(); shot("a2-written"); let b = says(); expect((b?.ink ?? 0) > 40 && b?.y == a?.y && b?.scale == 1, "four strokes of a finger: ink \(b?.ink ?? -1), the page where it was \(a?.y ?? -1) \(b?.y ?? -2), as large \(b?.scale ?? 0)")
    press("keep"); rest(0.15); shot("a3-kept"); rest(0.3); shot("a4-on-its-way"); until("the strip gone") { $0.box["strip"] == nil }; until("the name in its corner") { $0.box["name"] != nil }; rest(1.4); shot("a5-corner"); errs("signed the first time")
    open("/p/" + (ids["juno"] ?? "") + "#sign", "paper"); rest(2.5); expect(says()?.box["strip"] == nil, "and is not asked again"); shot("a6-again")
  }
  // In Edit profile: a clean strip at a tap straight after a flick; signed again; the old one put back.
  func test2Edit() {
    open("/you/edit", "open"); rest(0.6); shot("b1-edit"); press("open"); until("the strip") { $0.box["strip"] != nil }; rest(0.8); shot("b2-strip")
    stroke((0.15, 0.7), (0.85, 0.3), true); let was = says()?.ink ?? 0; press("over"); until("a clean strip, at the tap straight after a flick", 4) { $0.ink == 0 }; expect(was > 10 && says()?.ink == 0, "started over at the first tap: ink \(was), then \(says()?.ink ?? -1)")
    sign(); press("keep"); until("it says so", 12) { $0.said.hasPrefix("That") }; rest(1.4); shot("b3-new"); tell("said: " + (says()?.said ?? "")); press("back"); until("the old one", 12) { $0.said.hasPrefix("The old") }; rest(1.0); shot("b4-back"); errs("Edit profile")
  }
  // A post whose words come with the evening: touched, and back; in full screen the same.
  func test3Evening() {
    open("/p/" + (ids["theo"] ?? ""), "paper"); rest(3.0); until("signed, once it is drawn", 90) { $0.box["name"] != nil }; rest(1.2); shot("c1-signed"); press("name")
    for i in 2...8 { shot("c\(i)-dusk"); rest(0.12) }
    until("its words") { $0.side == "bloob" && !$0.flying }; rest(0.5); shot("c9-night"); press("name"); rest(0.9); shot("c10-morning"); until("the drawing") { $0.side == "skribl" && !$0.flying }; rest(0.5); shot("c11-back"); errs("a post by evening")
    press("full"); until("full screen") { $0.box["exit"] != nil }; rest(3.4); shot("c12-full"); press("name"); until("its words, there") { $0.side == "bloob" && !$0.flying }; rest(0.5); shot("c13-full-night"); press("name"); until("the drawing, there") { $0.side == "skribl" && !$0.flying }; rest(0.6); shot("c14-full-back"); errs("full screen by evening")
  }
  // Home, left alone: the first name does it by itself, and says how.
  func test4Home() {
    open("/?feed=everyone&tip", "paper"); until("the line under it", 30) { $0.box["tip"] != nil }; rest(0.5); shot("d1-tip"); tell("said: " + (says()?.said ?? "")); for i in 2...5 { rest(0.35); shot("d\(i)-by-itself") }
    until("the words", 20) { $0.side == "bloob" }; rest(0.6); shot("d6-words"); until("back", 20) { $0.side == "skribl" && !$0.flying }; until("the line gone", 20) { $0.box["tip"] == nil }; rest(0.5); shot("d7-after"); errs("Home, by itself")
  }
  // The page a link opens, its words out of the drawing's own ink; the corners of its paper all the while.
  func test5Link() {
    open("/s/" + (ids["link"] ?? ""), "paper"); rest(3.0); until("signed", 90) { $0.box["name"] != nil }; rest(1.0); shot("f1-link"); press("name"); for i in 2...5 { shot("f\(i)-ink") }
    until("its words") { $0.side == "bloob" && !$0.flying }; rest(0.6); shot("f6-words"); press("name"); until("the drawing") { $0.side == "skribl" && !$0.flying }; rest(0.6); shot("f7-back"); errs("a link")
  }
  // The Post sheet: their name on its picture, and how the words come.
  func test6Sheet() {
    open("/skribl-pad?lab-post", "post"); rest(1.0); press("post"); until("the sheet") { $0.box["s:evening"] != nil }; rest(2.2); shot("g1-sheet"); let a = says(); expect(a?.comes == "ink" && a?.box["name"] != nil, "their name on the picture, and Ink until another is picked: \(a?.comes ?? "")")
    press("s:evening"); rest(1.2); shot("g2-shown"); until("the words, on the picture") { $0.side == "bloob" && !$0.flying }; rest(0.5); shot("g3-evening"); expect(says()?.comes == "evening", "picked: \(says()?.comes ?? "")")
    press("name"); until("the drawing") { $0.side == "skribl" && !$0.flying }; rest(0.5); shot("g4-back"); errs("the Post sheet")
  }
  // The name slid there with a finger: what says that it slides, where it is let go, a tap straight after a flick, and no further than its paper.
  func slide(_ fx: Double, _ fy: Double, _ quick: Bool = false) {
    guard let p = on("name"), let q = on("paper", fx, fy) else { return }
    p.press(forDuration: 0.05, thenDragTo: q, withVelocity: quick ? .fast : .default, thenHoldForDuration: quick ? 0 : 0.1)
  }
  func test7Slide() {
    open("/skribl-pad?lab-post", "post"); rest(1.0); press("post"); until("the sheet") { $0.box["s:evening"] != nil }; until("the tip", 8) { $0.box["hint"] != nil }; shot("h1-tip"); rest(0.35); shot("h2-nudge"); rest(1.6)
    let a = says(); slide(0.3, 0.35); rest(0.5); let b = says(); shot("h3-slid")
    if let n = b?.box["name"], let f = b?.box["paper"] {
      let x = (n[0] + n[2] / 2 - f[0]) / f[2], y = (n[1] + n[3] / 2 - f[1]) / f[3]
      expect(abs(x - 0.3) < 0.04 && abs(y - 0.35) < 0.05 && b?.place != "", "slid, it stands where it was let go: \(x) \(y), kept as \(b?.place ?? "")"); expect(a?.box["sheet"] == b?.box["sheet"] && a?.box["paper"] == b?.box["paper"], "and the sheet under it has not moved: \(a?.box["sheet"] ?? []) \(b?.box["sheet"] ?? [])")
    } else { expect(false, "no name to be seen after it was slid") }
    expect(b?.side == "skribl" && b?.box["hint"] == nil, "a slide is no touch, and what said it has gone")
    slide(0.7, 0.7, true); press("name"); until("its words, at a tap straight after a flick", 8) { $0.side == "bloob" && !$0.flying }; rest(0.4); shot("h4-words"); press("name"); until("the drawing") { $0.side == "skribl" && !$0.flying }
    slide(1.2, 1.15); rest(0.4); shot("h5-edge"); expect(says()?.place == "1 1", "carried off the paper it stops at its edge: \(says()?.place ?? "")"); errs("sliding")
  }
  // Report a problem, with the phone's own keyboard: opened calm, the field touched, the sheet standing on the keys with Send over them; typed, and sent.
  func test8Report() {
    open("/skribl-pad?lab-post", "post"); rest(1.0); press("dots"); until("the menu") { $0.box["report"] != nil }; rest(0.8); press("report"); until("the sheet") { $0.box["rsheet"] != nil }; rest(1.0); shot("r1-open")
    expect(!app.keyboards.element.exists || app.keyboards.element.frame.minY >= 870, "it opens calm: no keyboard yet"); press("rwords"); rest(2.0); shot("r2-keys")
    let a = says(), k = app.keyboards.element.frame, off = a?.box["seen"]?[1] ?? 0
    if let s = a?.box["rsend"], let w = a?.box["rwords"] {
      let foot = s[1] + s[3] - off + top, head = w[1] - off + top
      expect(foot <= Double(k.minY) + 1 && head >= top, "the field and Send are both over the keyboard: the field from \(head), Send to \(foot), the keys from \(k.minY); seen \(a?.box["seen"] ?? [])")
    } else { expect(false, "no Send to be seen: " + raw().prefix(700)) }
    for c in ["m", "y", "space", "s", "o", "n", "g"] { let q = app.keyboards.keys[c].firstMatch; if q.exists { q.tap() } else { app.keyboards.keys[c.uppercased()].firstMatch.tap() } }
    rest(0.6); shot("r3-typed"); press2("rsend"); until("sent", 20) { $0.box["rsent"] != nil }; rest(0.9); shot("r4-sent"); expect((says()?.said ?? "").contains("Sent. Thank you."), "sent, it says so: \(says()?.said ?? "")"); errs("a problem told")
  }
  // (a press where the page is seen from further down: the keyboard up)
  func press2(_ n: String) { guard let r = says()?.box[n] else { return tell("NOT  no box for " + n) }; at(r[0] + r[2] / 2, r[1] + r[3] / 2 - (says()?.box["seen"]?[1] ?? 0)).tap() }
}
