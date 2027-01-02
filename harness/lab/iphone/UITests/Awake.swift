import XCTest

struct AwakeSaid: Decodable { var at = "", has = false, safe = false, log: [String] = [], now = 0, plays = "", awake = false, box: [String: [Double]] = [:] }

/// The screen stays on while a drawing plays (Jan 1), on Apple's own iPhone: what it answers to a page that asks, pressed by a finger and pressed by nobody. (That the glass does not dim only a phone in a hand shows: a simulator's never does.)
final class Awake: XCTestCase {
  var app = XCUIApplication()
  let E = ProcessInfo.processInfo.environment
  lazy var out = E["LAB_OUT"] ?? "/tmp/lab"; lazy var site = E["LAB_SITE"] ?? "http://localhost:5001"; lazy var script = E["LAB_SCRIPT"] ?? "/tmp/lab/say.js"; lazy var link = E["LAB_LINK"] ?? ""
  let bar = 62.0
  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: "http://localhost:8765/note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func raw() -> String { app.descendants(matching: .any)["says"].firstMatch.label }
  func says() -> AwakeSaid { (try? JSONDecoder().decode(AwakeSaid.self, from: Data(raw().utf8))) ?? AwakeSaid() }
  @discardableResult func until(_ what: String, _ most: Double = 20, _ f: (AwakeSaid) -> Bool) -> AwakeSaid {
    let t = Date(); while Date().timeIntervalSince(t) < most { let s = says(); if f(s) { return s }; rest(0.12) }
    tell("NOT  waited for " + what + ": " + raw().prefix(900)); return says()
  }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }
  func open(_ path: String, _ need: String) {
    app.terminate(); app.launchEnvironment["LAB_URL"] = site + path; app.launchEnvironment["LAB_SCRIPT"] = script
    if let c = E["LAB_COOKIE"] { app.launchEnvironment["LAB_COOKIE"] = c }
    app.launch(); let s = until("the page, its " + need, 90) { $0.box[need] != nil }; rest(1.5); tell("open \(path): it can be asked \(s.has), a page it trusts \(s.safe)")
  }
  func press(_ n: String, _ fx: Double = 0.5, _ fy: Double = 0.5) {
    guard let r = says().box[n] else { tell("NOT  no box for " + n + ": " + raw().prefix(500)); return }
    app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: r[0] + r[2] * fx, dy: r[1] + r[3] * fy + bar)).tap()
  }
  func last(_ s: AwakeSaid, _ w: String) -> Bool { s.log.last(where: { !$0.hasSuffix("touchend") && !$0.hasSuffix("click") })?.contains(w) == true }
  /// The link's page: Play, a pause, and Play again long after.
  func test1Link() {
    open(link, "play"); expect(says().log.isEmpty, "nothing asked before Play: \(says().log)")
    press("play"); var s = until("its yes", 12) { $0.log.contains { $0.contains(" yes") || $0.contains(" no") } }; expect(last(s, "yes"), "Play, by a finger: \(s.log)")
    rest(1.5); press("play"); s = until("its letting go", 5) { self.last($0, "let go") }; expect(last(s, "let go"), "paused: \(s.log)")
    rest(7); press("play"); s = until("its yes again", 8) { self.last($0, "yes") }; expect(last(s, "yes"), "Play again, seven seconds after: \(s.log)")
  }
  /// A page that asks by itself, untouched; and then touched.
  func test2Alone() {
    open(link + "?alone", "play"); rest(2); var s = says(); expect(last(s, "no"), "asked with nobody's touch: \(s.log)")
    press("play"); s = until("its yes", 12) { self.last($0, "yes") }; expect(last(s, "yes"), "and then Play: \(s.log)")
  }
  /// Given once: and asked again six seconds on, by nobody's finger.
  func test4Again() {
    open(link + "?again", "play"); press("play"); var s = until("its yes", 12) { $0.log.contains { $0.contains(" yes") } }; tell("once given: \(s.log)")
    s = until("its own asking", 25) { $0.log.contains { $0.contains("BY ITSELF") } }; rest(3); s = says(); let i = s.log.lastIndex { $0.contains("BY ITSELF") } ?? 0
    expect(s.log[i...].contains { $0.contains(" yes") }, "asked again by itself: \(s.log)")
  }
  /// Home: a card's drawing played where it stands; then its own page, opened by a tap, where it plays by itself.
  func test3Home() {
    open("/?feed=everyone", "drawing"); press("drawing"); var s = until("its yes", 20) { $0.log.contains { $0.contains(" yes") || $0.contains(" no") } }; expect(last(s, "yes"), "Home, the drawing pressed: \(s.log), \(s.plays)")
    press("words"); s = until("its own page", 30) { $0.at.hasPrefix("/p/") && $0.box["drawing"] != nil }; rest(4); s = says(); tell("its own page, playing by itself (\(s.plays)), untouched: \(s.log)")
    press("drawing"); rest(1); press("drawing"); s = until("its yes", 8) { self.last($0, "yes") }; expect(last(s, "yes"), "touched: \(s.log), \(s.plays)")
  }
}
