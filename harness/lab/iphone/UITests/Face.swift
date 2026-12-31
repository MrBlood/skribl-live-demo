import XCTest

struct FaceSaid: Decodable { let at: String; let mode: String; let sel: String; let scroll: Int; let zoom: Double; let top: Int; let errs: [String]; let trail: String; let can: Bool; let note: String; let box: [String: [Double]] }

/// "Let it blink" (Dec 31), on Apple's own iPhone: a finger kept on somebody's face, one that goes on to scroll, and your own eyes drawn closed.
final class Face: XCTestCase {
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
  func says() -> FaceSaid? { try? JSONDecoder().decode(FaceSaid.self, from: Data(raw().utf8)) }
  func open(_ path: String, _ box: String) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script; if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }; app.launch()
    until("the page, its " + box, 60) { $0.box[box] != nil }; tell("open " + path)
  }
  @discardableResult func until(_ what: String, _ most: Double = 14, _ f: (FaceSaid) -> Bool) -> FaceSaid? {
    let t = Date(); while Date().timeIntervalSince(t) < most { if let s = says(), f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + bar - Double(says()?.top ?? 0))) }
  func on(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) -> XCUICoordinate? { guard let r = says()?.box[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(500)); return nil }; return at(r[0] + r[2] * fx, r[1] + r[3] * fy) }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  /// What happened from the last finger down on, out of the page's own words.
  func since(_ s: FaceSaid?) -> [String] { let all = (s?.trail ?? "").components(separatedBy: " | "); guard let i = all.lastIndex(where: { $0.hasSuffix(" pointerdown") }) else { return all }; return Array(all[i...]) }
  func test1Kept() {
    for (n, who) in [("a", "theo"), ("b", "pip")] {
      open("/@" + who, "face"); until("it has drawn itself", 30) { $0.mode == "rest" }; rest(1.6); shot(n + "1-open")
      tell("press begins " + n); on("face", 0.5, 0.6)?.press(forDuration: 2.6); tell("press ends " + n); rest(0.7); shot(n + "3-after")
      let s = says(), t = since(s), up = t.firstIndex { $0.hasSuffix(" pointerup") } ?? t.count, held = t[..<up].map { $0.split(separator: " ").dropFirst().joined(separator: " ") }
      tell(who + ": " + t.joined(separator: " | "))
      expect(held.contains("shut") && !held.contains("up") && !held.contains("pointercancel") && !held.contains("contextmenu") && t.count > up, who + ": shut for as long as a finger is there, with no menu and nothing taking the finger: " + held.joined(separator: ", "))
      expect((s?.sel ?? "x").isEmpty && s?.mode != "shut" && s?.zoom == 1, who + ": nothing chosen, not magnified, and open again (\(s?.mode ?? ""))"); expect((s?.errs ?? ["?"]).isEmpty, "no errors: \(s?.errs ?? [])")
    }
  }
  func test2Scroll() {
    open("/@theo", "face"); until("it has drawn itself", 30) { $0.mode == "rest" }; rest(1.6)
    let was = says()?.scroll ?? 0
    if let a = on("face", 0.5, 0.7) { a.press(forDuration: 0.35, thenDragTo: a.withOffset(CGVector(dx: 0, dy: -260))) }; rest(1.2)
    let s = says(); tell("scrolled: " + since(s).joined(separator: " | ")); expect(since(s).contains { $0.hasSuffix(" pointercancel") } && s?.mode != "shut", "a finger that goes on to push the page is let go: scrolled \(was) to \(s?.scroll ?? 0), \(s?.mode ?? "")"); shot("c1-scrolled")
  }
  func test3Draw() {
    open("/@juno", "face"); until("it has drawn itself", 30) { $0.mode == "drawn" }; rest(0.6); on("face")?.tap(); until("the sheet") { $0.box["row"] != nil }; rest(0.9); shot("d1-sheet")
    on("row")?.tap(); until("the step") { $0.box["stage"] != nil }; rest(1.6); shot("d2-step"); expect(says()?.can == false, "nothing to press yet")
    for (x0, x1) in [(0.318, 0.432), (0.574, 0.69)] { if let a = on("stage", x0, 0.565), let z = on("stage", x1, 0.565) { a.press(forDuration: 0.06, thenDragTo: z, withVelocity: 90, thenHoldForDuration: 0.02) }; rest(0.5) }
    rest(0.9); shot("d3-drawn"); let s = says(); expect(s?.can == true && s?.zoom == 1 && s?.scroll == 0, "two lines, and it can be kept (scroll \(s?.scroll ?? -1), zoom \(s?.zoom ?? 0))")
    on("use")?.tap(); let k = until("the page again", 40) { $0.note.contains("blinking") && $0.mode == "rest" }; tell("note: " + (k?.note ?? "")); expect(k?.note.contains("blinking") == true, "kept, and the page says so"); rest(2.2)
    let t = says()?.trail ?? ""; expect(t.contains(" shut"), "and it blinks: " + t); shot("d4-page"); expect((says()?.errs ?? ["?"]).isEmpty, "no errors: \(says()?.errs ?? [])")
  }
}
