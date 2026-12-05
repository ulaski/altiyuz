// macOS Vision ile görüntüden metin tanıma. Kullanım: swift ocr.swift <girdi_dizini> <çıktı_dizini>
// Her görüntü için <ad>.json: [{"t": metin, "x": sol, "y": üst, "w": genişlik, "h": yükseklik}] (0-1, üst-sol orijin)
import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
let inDir = URL(fileURLWithPath: args[1]), outDir = URL(fileURLWithPath: args[2])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let files = try FileManager.default.contentsOfDirectory(atPath: inDir.path).filter { $0.hasSuffix(".jpg") || $0.hasSuffix(".png") }.sorted()
for f in files {
    let url = inDir.appendingPathComponent(f)
    guard let img = NSImage(contentsOf: url), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["tr-TR", "en-US"]
    let h = VNImageRequestHandler(cgImage: cg, options: [:])
    try h.perform([req])
    var out: [[String: Any]] = []
    for o in req.results ?? [] {
        guard let c = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        out.append(["t": c.string, "x": b.minX, "y": 1 - b.maxY, "w": b.width, "h": b.height])
    }
    let data = try JSONSerialization.data(withJSONObject: out)
    try data.write(to: outDir.appendingPathComponent((f as NSString).deletingPathExtension + ".json"))
    print(f, out.count)
}
