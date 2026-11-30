import Foundation
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
 let url=URL(fileURLWithPath:path)
 let handler=VNImageRequestHandler(url:url,options:[:])
 let req=VNRecognizeTextRequest()
 req.recognitionLevel = .accurate
 req.recognitionLanguages = ["zh-Hans","en-US"]
 req.usesLanguageCorrection = false
 do {
 try handler.perform([req])
 let rows=(req.results ?? []).compactMap { obs -> [String:Any]? in
  guard let s=obs.topCandidates(1).first else {return nil}
  return ["text":s.string,"confidence":s.confidence,"box":[obs.boundingBox.minX,obs.boundingBox.minY,obs.boundingBox.width,obs.boundingBox.height]]
 }
 let data=try JSONSerialization.data(withJSONObject:rows,options:[.prettyPrinted,.sortedKeys])
 try data.write(to:URL(fileURLWithPath:path+".ocr.json"))
 print(path,rows.count)
 } catch { print("ERROR",path,error) }
}
