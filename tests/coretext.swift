import CoreText
import Foundation

// Registration is private to this test process and ends on process exit.
let directory = URL(fileURLWithPath: "dist/desktop", isDirectory: true)
let files = FileManager.default.enumerator(at: directory, includingPropertiesForKeys: nil)!

// Shape the actual run. A fallback face can otherwise silently supply a missing icon.
func shaped(_ text: String, _ font: CTFont) -> [CGGlyph] {
    let key = NSAttributedString.Key(kCTFontAttributeName as String)
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: [key: font]))
    var result = [CGGlyph]()
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let attrs = CTRunGetAttributes(run) as NSDictionary
        let actual = attrs[kCTFontAttributeName] as! CTFont
        precondition(CTFontCopyPostScriptName(actual) == CTFontCopyPostScriptName(font))
        var ids = [CGGlyph](repeating: 0, count: CTRunGetGlyphCount(run))
        CTRunGetGlyphs(run, CFRangeMake(0, 0), &ids)
        precondition(!ids.contains(0))
        result += ids
    }
    precondition(result.count == text.unicodeScalars.count)
    precondition(abs(CTLineGetTypographicBounds(line, nil, nil, nil) - Double(result.count * 10)) < 0.02)
    return result
}

var checked = 0
for case let url as URL in files where url.pathExtension == "ttf" {
    let expected = url.deletingPathExtension().lastPathComponent
    var error: Unmanaged<CFError>?
    guard CTFontManagerRegisterFontsForURL(url as CFURL, .process, &error) else {
        fatalError("Registration failed: \(expected) \(String(describing: error?.takeRetainedValue()))")
    }
    let font = CTFontCreateWithName(expected as CFString, 20, nil)
    precondition(CTFontCopyPostScriptName(font) as String == expected, expected)
    let local = url.deletingLastPathComponent().lastPathComponent != "Latin"
    let circles = "⓪①②⑨⑩⑪⑳Ⓐⓐ❶❿⓫➓◯"
    let sample = circles + "ABC123" + (local ? "中文字㉑㉟㊱㊿㊀㊉" : "")
    let codes = Array(sample.utf16)
    var glyphs = [CGGlyph](repeating: 0, count: codes.count)
    precondition(CTFontGetGlyphsForCharacters(font, codes, &glyphs, codes.count), expected)
    var advances = [CGSize](repeating: .zero, count: codes.count)
    CTFontGetAdvancesForGlyphs(font, .horizontal, glyphs, &advances, glyphs.count)
    let mono = expected.contains("Mono")
    if mono {
        precondition(CTFontGetSymbolicTraits(font).contains(.traitMonoSpace), expected)
        for op in ["->", "=>", "===", "!=", "<=", ">="] {
            let units = Array(op.utf16)
            var plain = [CGGlyph](repeating: 0, count: units.count)
            precondition(CTFontGetGlyphsForCharacters(font, units, &plain, units.count))
            let alternates = shaped(op, font)
            let connected = expected.contains("MonoNF") || expected.contains("MonoCode")
            precondition((plain != alternates) == connected, expected + " " + op)
        }
        if expected.contains("MonoNF") {
            _ = shaped("╭─╰─❯➜\u{e0a0}\u{e0b0}\u{e0b2}\u{f126}\u{f07c}\u{f179}\u{f02a2}", font)
        }
    }
    for (index, advance) in advances.enumerated() {
        if index < circles.utf16.count {
            precondition(abs(advance.width - (mono ? 10 : 20)) < 0.02, expected)
        } else if mono {
            let ascii = index < circles.utf16.count + 6
            precondition(abs(advance.width - (ascii ? 10 : 20)) < 0.02, expected)
        }
    }
    checked += 1
}
precondition(checked == 60)
print("CoreText: \(checked) fonts registered and measured in process scope.")
