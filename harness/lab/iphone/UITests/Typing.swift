import XCTest

struct Word: Decodable { let w: String; let x: Double; let y: Double; let i: Int }
struct Said: Decodable { let v: String; let a: Int; let b: Int; let on: Bool; let up: Bool; let words: [Word]; let vis: [Double] }

final class Typing: XCTestCase {
  var app = XCUIApplication()
  let out = ProcessInfo.processInfo.environment["LAB_OUT"] ?? "/tmp/lab", site = "http://localhost:8765/"
  let top = 62.0

  func tell(_ s: String) {
    var r = URLRequest(url: URL(string: site + "note")!); r.httpMethod = "POST"; r.httpBody = Data(("== " + s).utf8)
    let done = DispatchSemaphore(value: 0); URLSession.shared.dataTask(with: r) { _, _, _ in done.signal() }.resume(); _ = done.wait(timeout: .now() + 3)
  }
  func rest(_ s: Double) { Thread.sleep(forTimeInterval: s) }
  func shot(_ n: String) { try? XCUIScreen.main.screenshot().pngRepresentation.write(to: URL(fileURLWithPath: "\(out)/\(n).png")); tell("shot " + n) }
  func open(_ q: String) { app.terminate(); app.launchEnvironment["LAB_URL"] = site + "?tell&" + q; app.launch(); rest(2.2); tell("open " + q) }
  func at(_ x: Double, _ y: Double) -> XCUICoordinate { app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y + top)) }
  func says() -> Said? {
    let l = app.descendants(matching: .any)["says"].firstMatch.label
    return try? JSONDecoder().decode(Said.self, from: Data(l.utf8))
  }
  func word(_ w: String, _ n: Int = 0) -> Word? { let a = (says()?.words ?? []).filter { $0.w == w }; return a.count > n ? a[n] : nil }
  func keys(_ s: String) {
    let k = app.keyboards
    for c in s {
      switch c {
      case " ": k.keys["space"].firstMatch.tap()
      case "\n": let r = k.buttons["Return"].exists ? k.buttons["Return"] : k.buttons["return"]; r.firstMatch.tap()
      default:
        let lower = k.keys[String(c).lowercased()], upper = k.keys[String(c).uppercased()]
        if lower.exists { lower.firstMatch.tap() } else if upper.exists { upper.firstMatch.tap() } else if k.keys["more"].exists { k.keys["more"].firstMatch.tap(); k.keys[String(c)].firstMatch.tap(); if k.keys["more"].exists, k.keys["more"].label.contains("letters") || k.keys["letters"].exists { } }
      }
    }
  }
  func back(_ n: Int) { let k = app.keyboards.keys["delete"].firstMatch; for _ in 0..<n { k.tap() } }
  func expect(_ ok: Bool, _ w: String) { tell((ok ? "ok   " : "NOT  ") + w) }

  func ready() { for _ in 0..<60 { if says() != nil { return }; rest(0.25) } }
  func menu() -> String { app.menuItems.allElementsBoundByIndex.map { $0.label }.joined(separator: ", ") }
  let POEM = "Nobody asked her\nShe came with the house\nsat down in the sun"
  func say(_ t: String, _ more: String = "") -> String { more + "&text=" + t.addingPercentEncoding(withAllowedCharacters: .alphanumerics)! }

  func done() { let b = app.buttons.matching(NSPredicate(format: "label CONTAINS[c] 'done' OR identifier CONTAINS[c] 'done' OR label CONTAINS[c] 'check'")).firstMatch; if b.exists { b.tap() } else { XCUIApplication().coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: 359, dy: 505)).tap() } }
  func test1Write() {
    open("fresh"); ready(); at(200, 404).tap(); rest(2.5); shot("a1-keys"); keys("teh cat "); rest(0.8); tell("corrected by the phone: " + (says()?.v ?? "")); shot("a2-typed")
  }
  func test1bChoose() {
    open(say(POEM, "fresh")); ready(); if let w = word("came") { at(w.x + 5, w.y).tap(); rest(3); let q = says(); expect(q?.a == w.i + 4, "the first tap on came puts the caret at its end: \(q?.a ?? -1)") }
    for _ in 0..<3 { if let w = word("house") { at(w.x, w.y).doubleTap(); rest(1.4) }; if let q = says(), q.b > q.a { break } }
    let q = says(); expect(q != nil && q!.b - q!.a == 5, "two taps choose house: \(q?.a ?? -1) to \(q?.b ?? -1)"); shot("a5-chosen"); tell("the menu: " + menu())
    if app.menuItems["Copy"].exists { app.menuItems["Copy"].tap(); rest(0.8) }
    at(300, 250).tap(); rest(1); keys(" "); at(300, 250).press(forDuration: 1.0); rest(1)
    tell("the menu: " + menu()); if app.menuItems["Paste"].exists { app.menuItems["Paste"].tap(); rest(1); expect(says()?.v == POEM + " house", "pasted: " + (says()?.v ?? "")) } else { expect(false, "no Paste") }
    shot("a6-pasted"); done(); rest(1.6); shot("a7-rest-again"); let z = says(); expect(z?.on == false && z?.up == false, "and it all came back: writing \(z?.on ?? true), up \(z?.up ?? true)")
  }
  func test9Film() {
    open(say(POEM, "fresh")); ready(); at(200, 380).tap(); rest(4); done(); rest(2); tell("film up"); at(200, 380).tap(); rest(3); tell("film down"); done(); rest(2.5)
  }
  func test2Boxes() {
    open(say("Waited for it to come back every single day, quick and lazy, up on the wall by the old blue door where nobody ever thinks to look for a cat", "fresh&boxes")); ready(); at(300, 480).tap(); rest(2.5); shot("b1-boxes")
    if let w = word("single") { at(w.x, w.y).doubleTap(); rest(0.9); shot("b2-chosen") }
  }
  func test4Middle() {
    open("fresh&align=center&style=print&text=" + "Lines that stand in the middle\nof the paper, short and long".addingPercentEncoding(withAllowedCharacters: .alphanumerics)!)
    ready(); at(200, 404).tap(); rest(3); if let w = word("paper,") { at(w.x, w.y).doubleTap(); rest(0.9); shot("d1-middle"); keys("page"); rest(0.4); shot("d2-typed"); tell("changed: " + (says()?.v ?? "")) }
  }
}
extension XCUICoordinate {
  func swipeDownBy(_ dy: Double) { press(forDuration: 0.05, thenDragTo: withOffset(CGVector(dx: 0, dy: dy))) }
}
