# Pandoc 3.14 for Windows on Arm

[日本語](#日本語)

This recipe compiles Pandoc’s official WASI module ahead of time for Windows ARM64. The launcher runs that machine code with the ARM64 edition of Wasmtime 51.0.0. It uses the current directory for document access. External filters, rendering engines such as LaTeX and other tools that require spawning a process fall outside this WASI build.

Download the Windows ARM64 ZIP, extract it, and run `pandoc.cmd` from PowerShell. For example, if the extracted folder is beside your document, run `.\pandoc-wasi-3.14-windows-arm64\pandoc.cmd notes.md -o notes.docx`. The release also provides SHA-256 checksums and a source archive. [Download the tested release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1)

To build from the recipe in PowerShell on Windows on Arm, run the following commands from the catalog root. The build verifies both input archives against pinned SHA-256 digests and creates a new package directory. The test converts a document with a heading and bold text to DOCX and back.

```powershell
./ports/pandoc/build.ps1 -OutputDirectory ./pandoc-arm64
./ports/pandoc/check.ps1 -PackageDirectory ./pandoc-arm64
./pandoc-arm64/pandoc.cmd --version
./pandoc-arm64/pandoc.cmd notes.md -o notes.docx
```

Keep the launcher, runtime and precompiled module together. Start the launcher in the folder containing your documents and use relative paths. A native GHC-generated Windows ARM64 executable remains a separate port. macOS users can use Pandoc’s upstream Apple Silicon package. [Pandoc 3.14 source and binaries](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0 source and binaries](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64 checks](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)

## 日本語

Pandoc公式のWASIモジュールをWindows ARM64向けに事前コンパイルします。ランチャーはWasmtime 51.0.0のARM64版で生成した機械語を実行します。文書の入出力には実行時の作業フォルダーを使います。外部フィルターやLaTeXなど、別プロセスを起動する機能はこのWASI版の対象外です。

配布ZIPを展開し、PowerShellで `pandoc.cmd` を実行できます。文書と同じ場所に展開した場合は `.\pandoc-wasi-3.14-windows-arm64\pandoc.cmd notes.md -o notes.docx` で変換します。リリースにはSHA-256とソースアーカイブを添付しています。[検証済み版をダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1)

手元でビルドするには、Windows on ArmのPowerShellでカタログのルートから次のコマンドを実行します。ビルド時に公式配布物2件のSHA-256を照合し、新規フォルダーへ配置します。テストでは見出しと太字を含む文書をDOCXへ変換し、Markdownに戻して内容を照合します。

```powershell
./ports/pandoc/build.ps1 -OutputDirectory ./pandoc-arm64
./ports/pandoc/check.ps1 -PackageDirectory ./pandoc-arm64
./pandoc-arm64/pandoc.cmd --version
./pandoc-arm64/pandoc.cmd notes.md -o notes.docx
```

ランチャー・ランタイム・コンパイル済みモジュールは同じフォルダーに置きます。変換対象のフォルダーを作業フォルダーとし、ファイルは相対パスで指定します。Windows ARM64用のGHCネイティブ版は別途移植が必要です。Macでは公式のApple Silicon版を使えます。[Pandoc 3.14のソースと配布物](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0のソースと配布物](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64の検証履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)
