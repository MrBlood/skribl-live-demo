import XCTest

struct PostSaid: Decodable { let at: String; let side: String; let moving: Bool; let words: String; let ms: Int; let total: Int; let drawing: String; let over: Int; let push: Int; let y: Int; let sel: String; let v: String; let on: Bool; let up: Bool; let keys: Int; let says: String; let box: [String: [Double]]; let errs: [String]; let trail: String?; let picked: String?; let glides: String? }

/// A post with something on its back, on Apple's own iPhone: read with a finger, chosen, pushed up, in full screen, in BloobToob; and one made, in the editor over a page, on the phone's own keyboard.
final class Post: XCTestCase {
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
  func says() -> PostSaid? { try? JSONDecoder().decode(PostSaid.self, from: Data(raw().utf8)) }
  func open(_ path: String, _ box: String = "bloob") {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }; app.launch()
    until("the page, its " + box, 60) { $0.box[box] != nil }; rest(1.0); tell("open " + path)
  }
  @discardableResult func until(_ what: String, _ most: Double = 14, _ f: (PostSaid) -> Bool) -> PostSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + top)) }
  func on(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) -> XCUICoordinate? { guard let r = says()?.box[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(500)); return nil }; return at(r[0] + r[2] * fx, r[1] + r[3] * fy) }
  func press(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) { on(n, fx, fy)?.tap() }
  func push(_ n: String, _ a: Double, _ b: Double) { if let p = on(n, 0.5, a), let q = on(n, 0.5, b) { p.press(forDuration: 0.03, thenDragTo: q) } }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func line() -> String { guard let s = says() else { return "nothing" }; return "\(s.side) \(s.words) \(s.ms)/\(s.total) drawing \(s.drawing) push \(s.push)/\(s.over) y \(s.y) keys \(s.keys) at \(s.at) says \(s.says.prefix(34)) errs \(s.errs)" }
  func turn(_ to: String) { press(to); until("the " + to + " side") { $0.side == to && !$0.moving }; rest(0.2) }
  func where_(_ w: String) { if let s = says() { tell(w + ": " + ["head", "skribl", "bloob", "paper", "tools", "caret", "post", "line"].compactMap { n in s.box[n].map { n + " " + $0.map { String(Int($0)) }.joined(separator: ",") } }.joined(separator: "  ") + " | " + line()) } }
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
  func menu() -> String { app.menuItems.allElementsBoundByIndex.map { $0.label }.joined(separator: ", ") }

  // A post, the drawing going: turned over, its words write themselves; held, gone on with, whole; a word chosen with two taps; and the drawing where it was.
  func test1Read() {
    open("/p/" + (ids["theo"] ?? "")); until("the drawing going") { $0.drawing == "playing" }; rest(1.0); where_("a post"); shot("a1-drawing")
    turn("bloob"); until("the words going") { $0.words == "playing" && $0.ms > 1500 }; tell("written: " + line()); shot("a2-writing"); expect(says()?.drawing == "paused", "the drawing is held under them: \(says()?.drawing ?? "")")
    press("paper", 0.5, 0.86); rest(0.5); let h = says(); rest(0.6); expect(h?.words == "paused" && says()?.ms == h?.ms, "a tap holds them: " + line()); shot("a3-held")
    press("paper", 0.5, 0.86); rest(0.6); expect(says()?.words == "playing", "another goes on: " + line()); until("their end", 30) { $0.words != "playing" }; rest(0.8); shot("a4-whole"); where_("whole")
    for (n, fx) in [("line0", 0.1), ("line2", 0.5), ("line0", 0.62)] {
      on(n, fx)?.press(forDuration: 1.2); rest(1.0); let c = says(); tell("a finger held at \(fx) of \(n) chooses “\(c?.sel ?? "")” [\(c?.picked ?? "")]; the menu: " + menu()); shot("a5-chosen-\(n)-\(Int(fx * 100))")
      if app.menuItems["Copy"].exists { app.menuItems["Copy"].tap(); rest(0.6) }
      press("paper", 0.8, 0.9); rest(0.8); let d = says(); expect(d?.sel == "" && d?.words != "playing", "a tap lets go of it and does no more: “\(d?.sel ?? "")” \(d?.words ?? "")")
    }
    press("paper", 0.8, 0.9); rest(0.8); expect(says()?.words == "playing", "and the next writes them again: " + line())
    let q = says()?.drawing; turn("skribl"); rest(0.7); expect(says()?.drawing == "playing", "back on the drawing, which was \(q ?? ""), and it goes on: " + line()); shot("a6-back"); tell("errs \(says()?.errs ?? [])")
  }
  func test2Home() {
    open("/?feed=everyone&lab=" + (ids["theo"] ?? "")); rest(1.0); where_("Home"); shot("b1-home")
    turn("bloob"); rest(0.5); shot("b2-words"); expect(says()?.at == "/" && says()?.words != "playing", "on Home they are there, whole, and the post is not opened: " + line())
    press("paper", 0.5, 0.86); rest(2.4); shot("b3-writing"); expect(says()?.at == "/" && says()?.words == "playing", "a tap writes them: " + line()); where_("Home, written")
    turn("skribl"); rest(0.5); shot("b4-back")
  }
  // A song on a tall paper: more than it holds, pushed up with a finger; its full screen; its tabs there.
  func test3Song() {
    open("/p/" + (ids["mira"] ?? "") + "?down=90"); rest(1.5); where_("a tall one"); shot("c1-tall"); turn("bloob"); rest(2.0); press("paper", 0.5, 0.9); rest(0.4); let a = says()
    push("paper", 0.7, 0.3); rest(1.2); let b = says(); expect((b?.push ?? 0) > (a?.push ?? 0) + 40 && b?.y == a?.y, "a finger pushes the words, not the page: \(a?.push ?? -1) to \(b?.push ?? -1), page \(a?.y ?? -1) to \(b?.y ?? -1)"); shot("c2-pushed")
    press("full"); until("full screen") { $0.box["exit"] != nil }; rest(1.2); where_("full screen"); shot("c3-full"); press("skribl"); until("the drawing there") { $0.side == "skribl" }; rest(1.4); where_("full, the drawing"); shot("c4-full-drawing")
    rest(3.2); shot("c4b-stepped-back"); press("bloob"); until("the words there, at the first press, the controls away") { $0.side == "bloob" }; rest(1.0); where_("full, the words"); shot("c5-full-words")
    rest(3.4); press("skribl"); until("and the drawing, the same") { $0.side == "skribl" }; rest(0.6); press("bloob"); until("the words once more") { $0.side == "bloob" }; push("paper", 0.6, 0.35); rest(0.8); tell("pushed there: " + line())
    press("exit"); rest(1.2); if says()?.box["exit"] != nil && (says()?.box["paper"]?[2] ?? 0) > 390 { tell("still in it: its controls had stepped back, and the first tap brings them"); press("exit"); rest(1.4) }; where_("left"); shot("c6-left"); tell("errs \(says()?.errs ?? [])")
  }
  func test4Toob() {
    open("/watch?show=everyone&start=" + (ids["juno"] ?? "")); rest(1.5); where_("BloobToob"); shot("d1-toob"); turn("bloob"); rest(2.6); shot("d2-words"); tell("there: " + line())
    push("paper", 0.8, -0.9); rest(2.0); where_("a finger up it, to the next"); shot("d3-next"); turn("bloob"); rest(1.6); let a = says(); push("paper", 0.7, 0.3); rest(1.0); let b = says(); tell("a song's words pushed: \(a?.push ?? -1) to \(b?.push ?? -1) of \(b?.over ?? -1)"); shot("d4-song"); tell("errs \(says()?.errs ?? [])")
  }
  // ONE MADE: Make's Pad over the page, a line, words on its back on the phone's own keyboard, the sheet, just for me.
  func test5Make() {
    open("/explore?make", "make"); open("/explore?make", "make"); rest(0.6); press("make"); until("the Pad over the page", 40) { $0.box["tools"] != nil && $0.box["bloob"] != nil }; rest(1.8); where_("the Pad in a post"); shot("e1-pad")
    if let r = says()?.box["paper"] { at(r[0] + r[2] * 0.25, r[1] + r[3] * 0.35).press(forDuration: 0.05, thenDragTo: at(r[0] + r[2] * 0.75, r[1] + r[3] * 0.5)) }; rest(0.6); press("done"); rest(1.0)
    turn("bloob"); rest(0.6); shot("e2-blank"); press("paper", 0.5, 0.4); until("the keyboard") { $0.up && $0.keys > 100 }; rest(1.6); where_("typing, in a post"); tell("what moved: " + (says()?.trail ?? "")); shot("e3-keys")
    if let s = says(), let t = s.box["tools"] { expect(abs(t[1] + t[3] - Double(812 - s.keys)) <= 14, "the tools sit on the keyboard: their foot \(t[1] + t[3]), its top \(812 - s.keys)"); if let k = s.box["caret"] { expect(k[1] > 0 && k[1] + k[3] < t[1], "the caret is seen: \(k)") } }
    keys("nobody asked her\nshe came with the house\nand sat down in the sun\nas if she had always\nlived here"); rest(0.9); tell("typed: " + (says()?.v ?? "").replacingOccurrences(of: "\n", with: " / ")); where_("typed"); tell("what moved: " + (says()?.trail ?? "")); shot("e4-typed")
    if let s = says(), let t = s.box["tools"], let k = s.box["caret"] { expect(k[1] > 0 && k[1] + k[3] <= t[1] + 1, "five lines on, the caret is seen still: \(k), tools \(t[1])") }
    press("style"); rest(1.6); shot("e5-style"); press("skribl"); until("the drawing again") { $0.side == "skribl" && !$0.moving }; rest(1.8); where_("back on the drawing"); shot("e6-pad")
    press("post"); until("the sheet") { $0.box["s:go"] != nil }; rest(1.4); shot("e7-sheet"); press("s:bloob"); until("the words on the sheet") { $0.side == "bloob" && !$0.moving }; rest(0.6); shot("e8-sheet-words")
    press("s:me"); rest(0.9); shot("e9-me"); tell("glides: " + (says()?.glides ?? "")); press("s:go"); until("its post", 40) { $0.at.hasPrefix("/p/") }; until("its tabs", 20) { $0.box["bloob"] != nil }; rest(2.0); where_("posted"); shot("e10-posted"); turn("bloob"); rest(2.5); shot("e11-posted-words"); tell("glides: " + (says()?.glides ?? "")); tell("errs \(says()?.errs ?? [])")
  }
  func test6Link() {
    open("/s/" + (ids["link"] ?? "") + "?nobody"); rest(1.6); where_("a link"); shot("f1-link"); turn("bloob"); rest(2.6); shot("f2-link-words"); let a = says(); push("paper", 0.7, 0.3); rest(1.0); tell("pushed: \(a?.push ?? -1) to \(says()?.push ?? -1), page \(a?.y ?? -1) to \(says()?.y ?? -1)"); turn("skribl"); rest(0.8); shot("f3-link-back"); tell("errs \(says()?.errs ?? [])")
  }
  func test9Film() {
    open("/p/" + (ids["theo"] ?? "")); until("the drawing going") { $0.drawing == "playing" }; rest(1.6); tell("film bloob"); press("bloob"); rest(2.4); tell("film skribl"); press("skribl"); rest(2.0)
  }
}
