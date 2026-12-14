import CoreText
import Foundation

// Registration is private to this test process and ends on process exit.
let directory = URL(fileURLWithPath: "dist/desktop", isDirectory: true)
let files = FileManager.default.enumerator(at: directory, includingPropertiesForKeys: nil)!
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
    let sample = local ? "ABC123中文字" : "ABC123"
    let codes = Array(sample.utf16)
    var glyphs = [CGGlyph](repeating: 0, count: codes.count)
    precondition(CTFontGetGlyphsForCharacters(font, codes, &glyphs, codes.count), expected)
    var advances = [CGSize](repeating: .zero, count: codes.count)
    CTFontGetAdvancesForGlyphs(font, .horizontal, glyphs, &advances, glyphs.count)
    if expected.contains("Mono") {
        for (index, advance) in advances.enumerated() {
            precondition(abs(advance.width - (index < 6 ? 10 : 20)) < 0.02, expected)
        }
    }
    checked += 1
}
precondition(checked == 36)
print("CoreText: \(checked) fonts registered and measured in process scope.")
