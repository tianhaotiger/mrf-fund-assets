import Foundation
import Vision
import AppKit
let outputDirectory = CommandLine.arguments[1]
for path in CommandLine.arguments.dropFirst(2) {
    let url = URL(fileURLWithPath: path)
    let handler = VNImageRequestHandler(url: url)
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["en-US"]
    request.usesLanguageCorrection = false
    do {
        try handler.perform([request])
        let rows = (request.results ?? []).compactMap { observation -> [String: Any]? in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let box = observation.boundingBox
            return ["text": candidate.string, "confidence": candidate.confidence, "x": box.minX, "y": 1-box.maxY, "w": box.width, "h": box.height]
        }
        let data = try JSONSerialization.data(withJSONObject: rows, options: [.prettyPrinted, .sortedKeys])
        let destination = URL(fileURLWithPath: outputDirectory).appendingPathComponent(url.deletingPathExtension().lastPathComponent + ".json")
        try data.write(to: destination)
        print(destination.lastPathComponent)
    } catch { fputs("OCR failure \(path): \(error)\n", stderr) }
}
