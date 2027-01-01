import XCTest

struct FrontSaid: Decodable {
  var at = "", keys = 0, pad: Bool? = nil, side: String? = nil, moving: Bool? = nil, text: String? = nil, front: String? = nil
  var sheet: Bool? = nil, ink: Int? = nil, up: Bool? = nil, turning: Bool? = nil, rows: String? = nil
  var words: String? = nil, ms: Int? = nil, total: Int? = nil, drawing: String? = nil, says: String? = nil, lift: Bool? = nil, pen: Bool? = nil
  var box: [String: [Double]]? = nil, errs: [String]? = nil
}

/// A Bloob posted (Jan 1), on Apple's own iPhone: from Home's pencil to a post that writes itself, on its own and in front of a drawing.
final class Front: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"
  lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"
  lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"
  lazy var mark = E["LAB_MARK"] ?? ""
  let bar = 62.0, poem = "The hill remembers\neveryone who sat on it\nand watched the moon."
  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n)\(mark).png")); tell("shot " + n + mark) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> FrontSaid { (try? JSONDecoder().decode(FrontSaid.self, from: Data(raw().utf8))) ?? FrontSaid() }
  @discardableResult func until(_ what: String, _ most: Double = 20, _ f: (FrontSaid) -> Bool) -> FrontSaid {
    let t = Date(); while Date().timeIntervalSince(t) < most { let s = says(); if f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func open(_ path: String, _ need: String) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script
    if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }
    app.launch(); until("the page, its " + need, 60) { $0.box?[need] != nil }; rest(1.2); tell("open " + path)
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + bar)) }
  func press(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) {
    guard let r = says().box?[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(500)); return }
    at(r[0] + r[2] * fx, r[1] + r[3] * fy).tap()
  }
  func has(_ n: String) -> Bool { says().box?[n] != nil }
  /// From Home's own pencil: Make, its third door, and the words typed with the phone's keys.
  func begin() {
    // (The first page an iPhone just switched on opens is not awake at the first tap.)
    open("/?feed=everyone", "make"); var n = 0
    while !has("door") && n < 5 { press("make"); n += 1; let t = Date(); while !has("door") && Date().timeIntervalSince(t) < 5 { rest(0.15) } }
    tell("Make after \(n)"); until("Make's doors") { $0.box?["door"] != nil }; rest(0.9); shot("a1-doors")
    press("door"); until("the paper, on its words", 50) { $0.pad == true && $0.side == "bloob" && $0.moving == false && $0.box?["paper"] != nil }; rest(1.0)
    press("paper", 0.5, 0.4); until("its keys") { $0.keys > 200 }; rest(1.2)
    app.typeText(poem); let t = Date(); while says().text != poem && Date().timeIntervalSince(t) < 20 { rest(0.3) }; rest(0.6); let s = says(); expect(s.text == poem, "typed: " + (s.text ?? "").replacingOccurrences(of: "\n", with: " / ")); expect(s.box?["add"] != nil, "Add is there over the keys: \(s.box?["add"] ?? [])")
  }
  func sheet() {
    press("add"); until("the Post sheet") { $0.sheet == true && $0.box?["go"] != nil }; rest(1.6); let s = says()
    let go = s.box?["go"] ?? [0, 0, 0, 0], foot = go[1] + go[3]
    expect(s.keys < 60, "the keys are gone: \(s.keys)"); expect(foot > 300 && foot <= 812 - 34, "Post stands over the home bar: its foot \(foot) of 778")
    let shows: Bool = (s.ink ?? 0) > 20 || s.up == true; expect(shows, "its picture has the words on it: \(s.ink ?? -9) thousandths, \(s.up == true)"); tell("rows: " + (s.rows ?? ""))
  }
  /// Posted: its page, where it writes itself. (Juno has never signed: the sheet that asks comes up where there is a name to sign.)
  func posted() {
    press("go"); until("its page", 40) { $0.at.hasPrefix("/p/") && $0.box?["paper"] != nil }; rest(0.6)
    if has("later") { rest(0.8); shot("a5-sign"); press("later"); rest(1.0) }
    let s = until("it, writing itself", 12) { $0.words == "playing" && ($0.ms ?? 0) > 900 }; expect(s.words == "playing", "on its page it writes itself: \(s.words ?? "") \(s.ms ?? 0) of \(s.total ?? 0), the drawing \(s.drawing ?? "")")
  }
  func test1Alone() {
    begin(); shot("a2-typed"); sheet(); shot("a3-sheet"); let t = says(); expect(t.box?["over"] == nil, "nothing asks which side"); expect(!(t.rows ?? "").contains("Speed"), "nor anything of a drawing")
    posted(); shot("a6-page"); open("/?feed=everyone", "pill"); var s = says(); shot("a7-home")
    expect(s.says == "writes itself" && s.words == "" && (s.ink ?? 0) > 20, "on Home it is written already: \(s.says ?? ""), \(s.ink ?? -9)"); expect(s.box?["name"] == nil && s.pen != true, "no name to turn it, and no pen")
    press("pill"); s = until("it, writing itself on Home", 12) { $0.words == "playing" && ($0.ms ?? 0) > 1200 }; shot("a8-writing"); expect(s.words == "playing" && s.at == "/", "a tap writes it out, where it is: \(s.ms ?? 0)")
    expect((says().errs ?? []).isEmpty, "no errors: \(says().errs ?? [])")
  }
  /// In the evening: the sheet's picture at night, Home's, and its edge; then the name, and it gets light.
  func test3Evening() {
    begin(); press("toPad"); until("the drawing's side") { $0.side == "skribl" && $0.moving == false }; rest(0.8)
    if let r = says().box?["paper"] { at(r[0] + r[2] * 0.1, r[1] + r[3] * 0.75).press(forDuration: 0.05, thenDragTo: at(r[0] + r[2] * 0.9, r[1] + r[3] * 0.6)) }; rest(0.6)
    if has("done") { press("done"); rest(0.9) }; sheet(); press("appear"); until("the ways") { $0.box?["evening"] != nil }; rest(0.7); press("evening"); rest(3.8); shot("c1-sheet")
    posted(); rest(1.2); shot("c2-page"); open("/?feed=everyone", "name"); rest(0.6); shot("c3-home"); press("name"); rest(1.3); shot("c4-turning")
    let s = until("the drawing", 12) { $0.words == "" && $0.lift == false }; rest(0.9); shot("c5-drawing"); expect((s.says ?? "").hasPrefix("drawn in"), "it got light: \(says().says ?? "")")
    press("name"); rest(4.6); shot("c6-night"); expect(says().words != "", "and it is night again: \(says().words ?? "")"); expect((says().errs ?? []).isEmpty, "no errors: \(says().errs ?? [])")
  }
  func test2Front() {
    begin(); press("toPad"); until("the drawing's side") { $0.side == "skribl" && $0.moving == false }; rest(0.8)
    if let r = says().box?["paper"] { at(r[0] + r[2] * 0.1, r[1] + r[3] * 0.75).press(forDuration: 0.05, thenDragTo: at(r[0] + r[2] * 0.9, r[1] + r[3] * 0.6)) }; rest(0.6)
    if has("done") { press("done"); rest(0.9) }; shot("b1-drawn"); sheet(); var s = says(); shot("b2-sheet"); expect(s.front == "bloob" && s.box?["over"] != nil && s.up == true, "the words, begun first, are in front, and a button turns it over: \(s.front ?? "")")
    press("over"); rest(0.17); shot("b3-turning"); s = until("the drawing in front") { $0.front == "skribl" && $0.turning == false }; rest(0.5); shot("b4-over"); expect(s.up == false, "...and the drawing is what shows")
    press("over"); until("the words again") { $0.front == "bloob" && $0.turning == false && $0.up == true }; rest(0.4); posted(); rest(1.0); shot("b6-page")
    open("/?feed=everyone", "name"); s = says(); shot("b7-home"); expect(s.says == "writes itself" && s.pen == true, "on Home, with its maker's name and the pen: \(s.says ?? "")")
    press("name"); rest(0.9); shot("b8-turning"); s = until("the drawing", 12) { $0.words == "" && $0.lift == false }; rest(1.0); shot("b9-drawing"); expect((s.says ?? "").hasPrefix("drawn in"), "the name takes it to the drawing: \(says().says ?? "")")
    expect((says().errs ?? []).isEmpty, "no errors: \(says().errs ?? [])")
  }
}
