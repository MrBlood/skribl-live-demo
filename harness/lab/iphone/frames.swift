import AVFoundation
import AppKit
// frames FILM OUT.jpg WIDTH t t t ... : those moments of the film side by side
let a = CommandLine.arguments, asset = AVURLAsset(url: URL(fileURLWithPath: a[1])), g = AVAssetImageGenerator(asset: asset)
g.requestedTimeToleranceBefore = .zero; g.requestedTimeToleranceAfter = .zero; g.appliesPreferredTrackTransform = true
let w = CGFloat(Double(a[3])!), times: [Double] = a[4] == "each" ? stride(from: Double(a[5])!, to: Double(a[6])!, by: Double(a[7])!).map { $0 } : a[4...].map { Double($0)! }
var pics: [CGImage] = []
for t in times { if let i = try? g.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) { pics.append(i) } }
guard let one = pics.first else { print("no frames"); exit(0) }
let h = (w * CGFloat(one.height) / CGFloat(one.width)).rounded()
let c = CGContext(data: nil, width: Int((w + 6) * CGFloat(pics.count)), height: Int(h), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
c.setFillColor(NSColor.white.cgColor); c.fill(CGRect(x: 0, y: 0, width: c.width, height: c.height)); c.interpolationQuality = .high
for (k, p) in pics.enumerated() { c.draw(p, in: CGRect(x: CGFloat(k) * (w + 6), y: 0, width: w, height: h)) }
let r = NSBitmapImageRep(cgImage: c.makeImage()!)
try! r.representation(using: .jpeg, properties: [.compressionFactor: 0.72])!.write(to: URL(fileURLWithPath: a[2]))
