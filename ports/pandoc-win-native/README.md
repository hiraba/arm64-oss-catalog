# Pandoc 3.14 on Windows ARM64

The build uses the meop community test distribution of GHC 10.1.20261114 to compile Pandoc and its Haskell libraries on Windows ARM64. The upstream Pandoc source is pinned to commit `3dde36a9ddd68b8677397d9c59c891d9b8763b89`. The GHC bindist, Cabal installer, Haskell toolchain compatibility patches, and Pandoc source are checked against SHA-256 digests before use. Cabal uses the signed Hackage index as of 29 November 2026. [Pandoc source](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) · [Windows ARM64 GHC build](https://github.com/meop/ghc-windows-aarch64/releases/tag/ghc-10.1.20261114-02693d8b17)

To reproduce the GitHub Actions build, run these commands on Windows 11 ARM64 with Python 3, Git for Windows, curl.exe, and Windows tar. Use a short, new work directory. The x64 Cabal executable runs under Windows emulation and drives the ARM64 compiler and linker.

```powershell
python ports/pandoc-win-native/build.py C:\p output
python ports/pandoc-win-native/check.py output/pandoc.exe C:\p\ghc\mingw\bin\clang.exe
python ports/pandoc/check-native.py output/pandoc.exe
```

The test checks the machine type of the executable, converts Japanese Markdown to DOCX and back, and verifies that both a Lua filter and an external ARM64 JSON filter change the document text.

Revision 2 embeds a UTF-8 active code page in the existing Windows application manifest and corrects its ARM64 identity. This lets Lua open filter files such as `変換.lua` on English-language Windows. The manifest update preserves the original COFF symbols, string table and debug sections. The final archive is checked with Japanese-named Markdown, DOCX, Lua, and external Python filter files.

## 日本語

Windows ARM64上で、meopによるコミュニティ試験配布のGHC 10.1.20261114を使ってPandoc 3.14とHaskell依存ライブラリをコンパイルします。Pandocのソースはコミット `3dde36a9ddd68b8677397d9c59c891d9b8763b89` に固定しています。GHC、Cabal、互換性パッチ、Pandocソースの各配布物はSHA-256を照合してから展開します。Hackageは2026年11月29日時点の署名付きインデックスを使用します。

再現手順は上の3コマンドです。Windows 11 ARM64にPython 3、Git for Windows、curl.exe、Windows標準のtarを用意してください。短いパスの新しい作業ディレクトリを使います。ビルドを制御するCabalはWindowsのx64エミュレーションで動作し、コンパイラとリンカーはARM64版です。

試験では実行ファイルのCPU形式、日本語MarkdownからDOCXへの変換と読み戻し、Luaフィルターと外部ARM64 JSONフィルターによる本文の変更を確認します。

第2版では既存のWindowsアプリケーションマニフェストにUTF-8を指定し、CPU表記をARM64に修正しました。英語設定のWindowsでもLuaが `変換.lua` などの日本語名を開けます。マニフェストの更新時には元のCOFFシンボル表、文字列表、デバッグセクションを保持します。配布ZIPを展開し、日本語名のMarkdown、DOCX、Lua、外部Pythonフィルターで試験します。
