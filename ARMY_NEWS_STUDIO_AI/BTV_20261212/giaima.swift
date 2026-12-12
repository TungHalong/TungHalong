// Phương án ngoại tuyến trên macOS khi Python chưa có cryptography.
import CryptoKit
import Foundation
let bytes = FileHandle.standardInput.readDataToEndOfFile()
guard CommandLine.arguments.count == 2, bytes.count >= 60 else { exit(2) }
let key = SymmetricKey(data: bytes.prefix(32))
let box = try AES.GCM.SealedBox(combined: Data(bytes.dropFirst(32)))
let clear = try AES.GCM.open(box, using: key, authenticating: Data(CommandLine.arguments[1].utf8))
FileHandle.standardOutput.write(clear)
