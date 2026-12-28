import UIKit
import WebKit

/// The page as the Home Screen app frames it on an iPhone 17: 402 by 812 under the status bar, the home bar's 34 its own.
/// What the page says of itself (window.LAB(), a string) is put in a label the test can read.
@main
final class App: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  func application(_ a: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    let w = UIWindow(frame: UIScreen.main.bounds); w.rootViewController = Page(); w.makeKeyAndVisible(); window = w; return true
  }
}

final class Page: UIViewController {
  // A script of the lab's own, put into the page as it begins (LAB_SCRIPT, a file on the Mac): the page is served as it is.
  let web: WKWebView = {
    let c = WKWebViewConfiguration()
    if let p = ProcessInfo.processInfo.environment["LAB_SCRIPT"], let s = try? String(contentsOfFile: p, encoding: .utf8) { c.userContentController.addUserScript(WKUserScript(source: s, injectionTime: .atDocumentStart, forMainFrameOnly: true)) }
    return WKWebView(frame: .zero, configuration: c)
  }(), says = UILabel()
  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = UIColor(red: 0.97, green: 0.96, blue: 0.98, alpha: 1)
    web.scrollView.contentInsetAdjustmentBehavior = .never
    web.isInspectable = true
    says.font = .systemFont(ofSize: 1); says.textColor = .clear; says.accessibilityIdentifier = "says"; says.isAccessibilityElement = true
    for v in [web, says] as [UIView] { v.translatesAutoresizingMaskIntoConstraints = false; view.addSubview(v) }
    NSLayoutConstraint.activate([web.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor), web.bottomAnchor.constraint(equalTo: view.bottomAnchor), web.leadingAnchor.constraint(equalTo: view.leadingAnchor), web.trailingAnchor.constraint(equalTo: view.trailingAnchor),
      says.topAnchor.constraint(equalTo: view.topAnchor), says.leadingAnchor.constraint(equalTo: view.leadingAnchor), says.widthAnchor.constraint(equalToConstant: 40), says.heightAnchor.constraint(equalToConstant: 4)])
    let u = ProcessInfo.processInfo.environment["LAB_URL"] ?? "http://localhost:8765/"
    let go = { [web] in _ = web.load(URLRequest(url: URL(string: u)!, cachePolicy: .reloadIgnoringLocalCacheData)) }
    // (Who is looking, where the lab says: LAB_COOKIE, name=value.)
    if let c = ProcessInfo.processInfo.environment["LAB_COOKIE"], let i = c.firstIndex(of: "="), let k = HTTPCookie(properties: [.domain: "localhost", .path: "/", .name: String(c[..<i]), .value: String(c[c.index(after: i)...]), .expires: Date(timeIntervalSinceNow: 86400)]) {
      web.configuration.websiteDataStore.httpCookieStore.setCookie(k) { go() }
    } else { go() }
    Timer.scheduledTimer(withTimeInterval: 0.15, repeats: true) { [weak self] _ in
      if let c = self?.web.themeColor { self?.view.backgroundColor = c }      // (what is behind the clock, as a Home Screen app has it)
      self?.web.evaluateJavaScript("window.LAB ? window.LAB() : ''") { v, _ in self?.says.accessibilityLabel = (v as? String) ?? "" }
    }
  }
}
