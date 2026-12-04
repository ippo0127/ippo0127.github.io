// スライドの PDF から、\uncover や \pause で途中まで見せているページを取り除く。
// あるページに描かれているものがすべて次のページにもあれば、そのページを捨てる（見た目で比べるので Beamer 以外の PDF にも使える）。
// 使い方: swift scripts/drop-overlay-pages.swift --write <出力フォルダ> static/files/<名前>-slides.pdf
// 出力を確認してから static/files/ の元のファイルと置き換える。

import PDFKit
import AppKit
import Foundation
// Page i is an "overlay step" if, rendered at width W, every ink pixel of page i is (within 1px) ink in page i+1,
// and page i+1 has more ink. Prints the groups and, with --write OUT, writes a PDF keeping only the last page of each group.
let W = 480
func ink(_ page: PDFPage) -> (w: Int, h: Int, px: [UInt8]) {
    let box = page.bounds(for: .mediaBox)
    let h = Int((CGFloat(W) * box.height / box.width).rounded())
    var px = [UInt8](repeating: 255, count: W * h)
    let cs = CGColorSpaceCreateDeviceGray()
    px.withUnsafeMutableBytes { buf in
        let ctx = CGContext(data: buf.baseAddress, width: W, height: h, bitsPerComponent: 8, bytesPerRow: W, space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: W, height: h))
        ctx.scaleBy(x: CGFloat(W) / box.width, y: CGFloat(h) / box.height)
        ctx.translateBy(x: -box.minX, y: -box.minY)
        page.draw(with: .mediaBox, to: ctx)
    }
    return (W, h, px)
}
func isInk(_ v: UInt8) -> Bool { v < 200 }
var args = Array(CommandLine.arguments.dropFirst())
var out: String? = nil
if let k = args.firstIndex(of: "--write") { out = args[k+1]; args.removeSubrange(k...k+1) }
for path in args {
    guard let doc = PDFDocument(url: URL(fileURLWithPath: path)) else { continue }
    let n = doc.pageCount
    let imgs = (0..<n).map { ink(doc.page(at: $0)!) }
    var keep: [Int] = [], groups: [[Int]] = [], cur: [Int] = [], worst: [String] = []
    for i in 0..<n {
        cur.append(i)
        var step = false
        if i + 1 < n {
            let a = imgs[i], b = imgs[i+1]
            if a.w == b.w && a.h == b.h {
                var inkA = 0, miss = 0, inkB = 0
                for y in 0..<a.h { for x in 0..<a.w {
                    if isInk(b.px[y*a.w+x]) { inkB += 1 }
                    guard isInk(a.px[y*a.w+x]) else { continue }
                    inkA += 1
                    var found = false
                    for dy in -1...1 { for dx in -1...1 {
                        let yy = y+dy, xx = x+dx
                        if yy >= 0 && yy < a.h && xx >= 0 && xx < a.w && isInk(b.px[yy*a.w+xx]) { found = true }
                    } }
                    if !found { miss += 1 }
                } }
                let frac = inkA > 0 ? Double(miss) / Double(inkA) : 1
                step = inkA > 0 && frac < 0.002 && (inkB > inkA || (miss == 0 && inkB == inkA))
                if step && miss > 0 { worst.append("p\(i+1):\(miss)px") }
            }
        }
        if !step { groups.append(cur); keep.append(i); cur = [] }
    }
    let multi = groups.filter { $0.count > 1 }.map { "\($0.first!+1)-\($0.last!+1)" }
    print("\((path as NSString).lastPathComponent): \(n) -> \(keep.count) pages; groups: \(multi.joined(separator: " "))\(worst.isEmpty ? "" : "; near-misses: " + worst.joined(separator: " "))")
    if let out = out {
        let newDoc = PDFDocument()
        for (j, i) in keep.enumerated() { newDoc.insert(doc.page(at: i)!.copy() as! PDFPage, at: j) }
        let dest = (out as NSString).appendingPathComponent((path as NSString).lastPathComponent)
        newDoc.write(to: URL(fileURLWithPath: dest))
    }
}
