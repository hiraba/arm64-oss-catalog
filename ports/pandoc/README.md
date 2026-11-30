# Pandoc 3.14 for Windows on Arm

[日本語](#日本語)

## Native Windows executable

Extract the [native Windows ARM64 release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2) and run `.\bin\pandoc.exe notes.md -o notes.docx` in PowerShell. The build includes Lua and Pandoc server support. Windows ARM64 tests converted Japanese documents and ran a Lua filter followed by an external JSON filter. [Build from source](../pandoc-win-native/) · [Windows test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46474935235/job/142046434768)

## WASI edition

This recipe compiles Pandoc’s official WASI module ahead of time for Windows ARM64. The launcher runs that machine code with the ARM64 edition of Wasmtime 51.0.0. It uses the current directory for document access. External filters, rendering engines such as LaTeX and other tools that require spawning a process fall outside this WASI build.

Download the Windows ARM64 ZIP, extract it, and run `pandoc.cmd` from PowerShell. For example, if the extracted folder is beside your document, run `.\pandoc-wasi-3.14-windows-arm64\pandoc.cmd notes.md -o notes.docx`. The release also provides SHA-256 checksums and a source archive. [Download the tested release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1)

To build from the recipe in PowerShell on Windows on Arm, run the following commands from the catalog root. The build verifies both input archives against pinned SHA-256 digests and creates a new package directory. The test converts a document with a heading and bold text to DOCX and back.

```powershell
./ports/pandoc/build.ps1 -OutputDirectory ./pandoc-arm64
./ports/pandoc/check.ps1 -PackageDirectory ./pandoc-arm64
./pandoc-arm64/pandoc.cmd --version
./pandoc-arm64/pandoc.cmd notes.md -o notes.docx
```

Keep the launcher, runtime and precompiled module together. Start the launcher in the folder containing your documents and use relative paths. macOS users can use Pandoc’s upstream Apple Silicon package. [Pandoc 3.14 source and binaries](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0 source and binaries](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64 checks](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)

### Early GHC 9.14 cross-compiler experiments

The GHC 9.14 stage-1 cross-compiler produced a Windows ARM64 PE, and that program printed its expected output on the Windows ARM64 runner. Pandoc uses Template Haskell splices to embed files such as DOCX resources. Compiling one splice failed to locate the target code interpreter. Passing `-fexternal-interpreter` then failed to find `ghc-iserv` in the compiler distribution. [Native GHC checks](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [Pandoc’s embedded data](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/src/Text/Pandoc/Data/BakedIn.hs)

The GHC guide describes using a host `iserv-proxy` with a target `remote-iserv`. The upstream compiler removed the network transport and proxy. Building the remaining 9.14 `remote-iserv` entry point against its declared `ghci` dependency failed on the missing `Remote.Slave` module. An external proxy implementation provides the transport and uses `GHCi.Server` on the target. [GHC guide](https://downloads.haskell.org/~ghc/9.14-latest/docs/users_guide/ghci.html#running-the-interpreter-on-a-different-host) · [Upstream removal](https://github.com/ghc/ghc/commit/6b2947d29c3d71599d90641bfdfb41d7fe7427ac) · [External interpreter](https://github.com/stable-haskell/iserv-proxy/blob/2d43a02ac27f5d52df22e75459ee61c901129ebb/src/IServ/Remote/Interpreter.hs)

On Windows ARM64, a separate program called the target GHC runtime linker directly on a small ARM64 COFF object. It rejected relocation type 4 (`IMAGE_REL_ARM64_PAGEBASE_REL21`). The corresponding GHC ARM64 relocation branch returns failure. The experimental cross compiler required additional target object-loading support. Select `ghc-probe` to repeat the native experiment or keep the default `wasi-aot` to build the distributed version. [Runtime-linker check](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [GHC relocation implementation](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/rts/linker/PEi386.c#L2349-L2367) · [Passing AOT check](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446665171)

## 日本語

### Windows ARM64ネイティブ版

[ネイティブ版ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2)を展開し、PowerShellで `.\bin\pandoc.exe notes.md -o notes.docx` を実行できます。LuaとPandocのサーバー機能を含みます。Windows ARM64で日本語DOCXの書き出しと再読み込み、Luaと外部JSONフィルターを続けて実行する試験に合格しました。[ビルド手順](../pandoc-win-native/#日本語) · [Windowsの試験ログ](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46474935235/job/142046434768)

### WASI版

Pandoc公式のWASIモジュールをWindows ARM64向けに事前コンパイルします。ランチャーはWasmtime 51.0.0のARM64版で生成した機械語を実行します。文書の入出力には実行時の作業フォルダーを使います。外部フィルターやLaTeXなど、別プロセスを起動する機能はこのWASI版の対象外です。

配布ZIPを展開し、PowerShellで `pandoc.cmd` を実行できます。文書と同じ場所に展開した場合は `.\pandoc-wasi-3.14-windows-arm64\pandoc.cmd notes.md -o notes.docx` で変換します。リリースにはSHA-256とソースアーカイブを添付しています。[検証済み版をダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1)

手元でビルドするには、Windows on ArmのPowerShellでカタログのルートから次のコマンドを実行します。ビルド時に公式配布物2件のSHA-256を照合し、新規フォルダーへ配置します。テストでは見出しと太字を含む文書をDOCXへ変換し、Markdownに戻して内容を照合します。

```powershell
./ports/pandoc/build.ps1 -OutputDirectory ./pandoc-arm64
./ports/pandoc/check.ps1 -PackageDirectory ./pandoc-arm64
./pandoc-arm64/pandoc.cmd --version
./pandoc-arm64/pandoc.cmd notes.md -o notes.docx
```

ランチャー・ランタイム・コンパイル済みモジュールは同じフォルダーに置きます。変換対象のフォルダーを作業フォルダーとし、ファイルは相対パスで指定します。Macでは公式のApple Silicon版を使えます。[Pandoc 3.14のソースと配布物](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0のソースと配布物](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64の検証履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)


### GHC 9.14クロスコンパイラーでの初期検証

GHC 9.14 stage 1で通常のHaskellプログラムをWindows ARM64用PEにリンクし、Windows ARM64ランナー上で期待した出力を確認しました。PandocはDOCXなどのデータ埋め込みにTemplate Haskellを使います。このスプライスをコンパイルするとターゲット用インタプリターを検出できず、`-fexternal-interpreter` を指定すると配布物に `ghc-iserv` がないために停止しました。[GHCの実機検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [Pandocのデータ埋め込み処理](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/src/Text/Pandoc/Data/BakedIn.hs)

GHCガイドには、ホスト側の `iserv-proxy` とターゲット側の `remote-iserv` を組み合わせる手順があります。上流のGHCはネットワーク通信部分とプロキシを削除しています。9.14に残る `remote-iserv` のソースを、その依存宣言どおり `ghci` とともにビルドすると、`Remote.Slave` が見つからず失敗しました。外部のプロキシ実装は独自の通信機能を提供し、ターゲット側で `GHCi.Server` を使用します。[GHCガイド](https://downloads.haskell.org/~ghc/9.14-latest/docs/users_guide/ghci.html#running-the-interpreter-on-a-different-host) · [上流の削除記録](https://github.com/ghc/ghc/commit/6b2947d29c3d71599d90641bfdfb41d7fe7427ac) · [外部実装](https://github.com/stable-haskell/iserv-proxy/blob/2d43a02ac27f5d52df22e75459ee61c901129ebb/src/IServ/Remote/Interpreter.hs)

Windows ARM64上でターゲット側のGHCランタイムリンカーを直接呼び、ARM64 COFFオブジェクトを読み込む試験も行いました。リンカーは再配置タイプ4（`IMAGE_REL_ARM64_PAGEBASE_REL21`）を処理できず終了しました。この型に対応するGHCのARM64コードは失敗を返します。このクロスコンパイラーで移植を進めるには、ターゲット側のオブジェクト読み込み対応も必要でした。ワークフローの `ghc-probe` で再検証できます。配布版は既定の `wasi-aot` でビルドします。[ランタイムリンカーの検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [GHCの再配置処理](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/rts/linker/PEi386.c#L2349-L2367) · [通常AOTの合格ログ](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446665171)
