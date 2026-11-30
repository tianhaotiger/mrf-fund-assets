import AppKit
import Foundation
import Vision

for file in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: file)
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        continue
    }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["en-US", "zh-Hans"]
    request.usesLanguageCorrection = false
    try VNImageRequestHandler(cgImage: image).perform([request])
    let lines = (request.results ?? []).compactMap { observation -> String? in
        guard let text = observation.topCandidates(1).first?.string else { return nil }
        let box = observation.boundingBox
        return String(format: "%.4f\t%.4f\t%@", 1 - box.midY, box.minX, text)
    }
    let output = url.deletingPathExtension().appendingPathExtension("ocr.txt")
    try lines.joined(separator: "\n").write(to: output, atomically: true, encoding: .utf8)
    print(output.path)
}
