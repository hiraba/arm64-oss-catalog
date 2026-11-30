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

Keep the launcher, runtime and precompiled module together. Start the launcher in the folder containing your documents and use relative paths. A separate build using GHC on Windows ARM64 produced a native `pandoc.exe` and passed Markdown, DOCX, Lua and external JSON filter tests on a Windows ARM64 runner. macOS users can use Pandoc’s upstream Apple Silicon package. [Native Windows build and tests](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46474935235) [Pandoc 3.14 source and binaries](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0 source and binaries](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64 checks](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)

### GHC cross-compiler status

The GHC 9.14 stage-1 cross-compiler produced a Windows ARM64 PE, and that program printed its expected output on the Windows ARM64 runner. Pandoc uses Template Haskell splices to embed files such as DOCX resources. Compiling one splice failed to locate the target code interpreter. Passing `-fexternal-interpreter` then failed to find `ghc-iserv` in the compiler distribution. [Native GHC checks](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [Pandoc’s embedded data](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/src/Text/Pandoc/Data/BakedIn.hs)

The GHC guide describes using a host `iserv-proxy` with a target `remote-iserv`. The upstream compiler removed the network transport and proxy. Building the remaining 9.14 `remote-iserv` entry point against its declared `ghci` dependency failed on the missing `Remote.Slave` module. An external proxy implementation provides the transport and uses `GHCi.Server` on the target. [GHC guide](https://downloads.haskell.org/~ghc/9.14-latest/docs/users_guide/ghci.html#running-the-interpreter-on-a-different-host) · [Upstream removal](https://github.com/ghc/ghc/commit/6b2947d29c3d71599d90641bfdfb41d7fe7427ac) · [External interpreter](https://github.com/stable-haskell/iserv-proxy/blob/2d43a02ac27f5d52df22e75459ee61c901129ebb/src/IServ/Remote/Interpreter.hs)

On Windows ARM64, a separate program called the target GHC runtime linker directly on a small ARM64 COFF object. It rejected relocation type 4 (`IMAGE_REL_ARM64_PAGEBASE_REL21`). The corresponding GHC ARM64 relocation branch returns failure. A working GHC port also needs target object loading. Select `ghc-probe` to repeat the native experiment or keep the default `wasi-aot` to build the distributed version. [Runtime-linker check](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [GHC relocation implementation](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/rts/linker/PEi386.c#L2349-L2367) · [Passing AOT check](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446665171)

### Native Windows ARM64 experiments

The Linux ARM64 cross build uses the Windows runtime from GHC 9.14's upstream CI archive. The preparation step rewrites the three Pandoc modules that use `file-embed` to encode their pinned data as byte literals. The `Text.Pandoc.Data.BakedIn` module has run on Windows ARM64 and reproduced all 248 input files byte for byte, including the two hidden OOXML relationship files. [Source, compiler and Windows resource test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46460636092)

The separate interpreter test runs a Windows ARM64 `GHCi.Server` process under Wine 10.7. A Linux launcher connects the compiler's inherited pipes to the interpreter, which in the linked test prelinked six GHC libraries and exposed 45,813 Haskell symbols through the Windows PE export table. Import libraries such as libpthread are resolved against their DLLs. A Template Haskell splice read a file through this interpreter and embedded its contents in a new Windows ARM64 executable. Running that executable returned the expected text. [Passing splice test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46463770836) · [Tested interpreter sources](https://github.com/hiraba/arm64-oss-catalog/tree/f5b6f6e/ports/pandoc/interpreter)

The experimental interpreter also builds the ARM64 COFF linker from Nithin Aashik's GHC merge request against the pinned 9.14 source. The patch retains the project's BSD license. [Upstream GHC merge request !16979](https://gitlab.haskell.org/ghc/ghc/-/merge_requests/16979)

The current interpreter registers 131,021 symbols from 14 target libraries directly with the GHC runtime. It sets `-fkeep-cafs` to retain statically linked Haskell values that future splices can reference, matching GHC’s own `iserv` entry point. With this setting, both a direct `withBinaryFile` splice and the upstream `file-embed` package read real binary input during compilation. The generated ARM64 executable reconstructed the bytes `00 41 ff 0d 0a` under Wine. [Passing object, splice and executable test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46473198205/job/142040283929) · [GHC’s runtime configuration](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/utils/iserv/cbits/iservmain.c)

The CLI build uses the GHC distribution’s `time` and `text` libraries and Lua’s cross-compile configuration. Source changes in Glob, hsc2hs and crypton select the native Windows ARM64 calling convention. The xml-conduit library uses Cabal’s standard build hooks because its custom setup executable configures its doctest suite. This recipe disables the optional HTTP server. The document conversion, Lua and external filter features are enabled. The workflow runs the resulting executable on Windows and checks a Markdown–DOCX round trip and a JSON filter. [Cross-build recipe](native-build.sh) · [Pinned source changes](hackage-arm64.py) · [Build history](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-native.yml)

The complete Linux ARM64 cross build produced Pandoc 3.14 for Windows, using GHC 9.14.1.20260916. The resulting 247,556,096-byte `pandoc.exe` has PE machine type `0xaa64` and SHA-256 `2de18dc9bcfd31e35ea92daa8352af0d4acdb66b1341ebe7f5f2b68daf8cba9d`. Its import table lists only Windows system DLLs and Universal CRT APIs. On the Windows 11 ARM64 runner it reported Lua 5.4, converted Markdown to DOCX and back, and invoked an external JSON filter. A separate target check reproduced all 248 embedded document resources. The cross-compiled executable is retained as a CI artifact. [Complete cross build](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426) · [Windows document and filter checks](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426/job/142076622200) · [Resource checks](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426/job/142076621632)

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

ランチャー・ランタイム・コンパイル済みモジュールは同じフォルダーに置きます。変換対象のフォルダーを作業フォルダーとし、ファイルは相対パスで指定します。別経路ではWindows ARM64上のGHCでネイティブの `pandoc.exe` を生成し、Windows ARM64ランナーでMarkdown、DOCX、Lua、外部JSONフィルターの試験に合格しました。Macでは公式のApple Silicon版を使えます。[Windows上でのネイティブビルドと試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46474935235) [Pandoc 3.14のソースと配布物](https://github.com/jgm/pandoc/releases/tag/3.14) · [Wasmtime 51.0.0のソースと配布物](https://github.com/bytecodealliance/wasmtime/releases/tag/v51.0.0) · [Windows ARM64の検証履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-arm64.yml)


### GHCクロスコンパイラーでの検証

GHC 9.14 stage 1で通常のHaskellプログラムをWindows ARM64用PEにリンクし、Windows ARM64ランナー上で期待した出力を確認しました。PandocはDOCXなどのデータ埋め込みにTemplate Haskellを使います。このスプライスをコンパイルするとターゲット用インタプリターを検出できず、`-fexternal-interpreter` を指定すると配布物に `ghc-iserv` がないために停止しました。[GHCの実機検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [Pandocのデータ埋め込み処理](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/src/Text/Pandoc/Data/BakedIn.hs)

GHCガイドには、ホスト側の `iserv-proxy` とターゲット側の `remote-iserv` を組み合わせる手順があります。上流のGHCはネットワーク通信部分とプロキシを削除しています。9.14に残る `remote-iserv` のソースを、その依存宣言どおり `ghci` とともにビルドすると、`Remote.Slave` が見つからず失敗しました。外部のプロキシ実装は独自の通信機能を提供し、ターゲット側で `GHCi.Server` を使用します。[GHCガイド](https://downloads.haskell.org/~ghc/9.14-latest/docs/users_guide/ghci.html#running-the-interpreter-on-a-different-host) · [上流の削除記録](https://github.com/ghc/ghc/commit/6b2947d29c3d71599d90641bfdfb41d7fe7427ac) · [外部実装](https://github.com/stable-haskell/iserv-proxy/blob/2d43a02ac27f5d52df22e75459ee61c901129ebb/src/IServ/Remote/Interpreter.hs)

Windows ARM64上でターゲット側のGHCランタイムリンカーを直接呼び、ARM64 COFFオブジェクトを読み込む試験も行いました。リンカーは再配置タイプ4（`IMAGE_REL_ARM64_PAGEBASE_REL21`）を処理できず終了しました。この型に対応するGHCのARM64コードは失敗を返します。GHCでの完全移植には、ターゲット側のオブジェクト読み込み対応も必要です。ワークフローの `ghc-probe` で再検証できます。配布版は既定の `wasi-aot` でビルドします。[ランタイムリンカーの検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446627587) · [GHCの再配置処理](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/rts/linker/PEi386.c#L2349-L2367) · [通常AOTの合格ログ](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446665171)

### Windows ARM64 ネイティブ版の実験

Linux ARM64 のクロスビルドには、GHC 9.14 の上流 CI が作成した Windows ランタイムを使用します。Pandoc の `file-embed` を使う3モジュールは、固定した入力をバイト列として埋め込む形に変換します。そのうち `Text.Pandoc.Data.BakedIn` は Windows ARM64 で実行し、OOXML の隠しリレーションシップファイル2件を含む全248ファイルが、元データとバイト単位で一致しました。[ビルド・Windows実機検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46460636092)

インタプリター単体試験では、Wine 10.7 上に Windows ARM64 の `GHCi.Server` を起動します。Linux 側でコンパイラーのパイプを接続し、この試験の Windows 側は静的リンクした GHC 基盤ライブラリ6件の45,813シンボルを PE のエクスポート表で公開します。libpthread などのインポートライブラリは対応する DLL を読み込みます。実際の Template Haskell スプライスで外部ファイルを読み、新しく生成した Windows ARM64 実行ファイルがその内容を表示することを確認しました。[合格ログ](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46463770836) · [検証に使ったソース](https://github.com/hiraba/arm64-oss-catalog/tree/f5b6f6e/ports/pandoc/interpreter)

実験用インタプリターには、Nithin Aashik 氏の GHC マージリクエストによる ARM64 COFF リンカーを固定版 9.14 に適用する手順もあります。配布する差分には上流の BSD ライセンスを同梱します。[上流GHCのマージリクエスト !16979](https://gitlab.haskell.org/ghc/ghc/-/merge_requests/16979)

現在のインタプリターはターゲット用ライブラリ14件の131,021シンボルをGHCランタイムに直接登録します。GHC本体の `iserv` と同様に `-fkeep-cafs` を指定し、後のスプライスが参照する静的なHaskellの値をGC後も保持します。この設定で `withBinaryFile` を直接使うスプライスと上流の `file-embed` の両方が、コンパイル中に実際のバイナリ入力を読み取れました。生成されたARM64実行ファイルをWineで動かし、`00 41 ff 0d 0a` の5バイトをすべて復元しました。[オブジェクト・スプライス・実行ファイルの合格ログ](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46473198205/job/142040283929) · [上流GHCのランタイム設定](https://github.com/ghc/ghc/blob/9033629ce22a4688976e97143a50ff0c7e5a9653/utils/iserv/cbits/iservmain.c)

CLIのビルドにはGHC配布物の `time` と `text`、Luaのクロスコンパイル設定を使います。Glob、hsc2hs、cryptonはWindows ARM64の呼び出し規約を選ぶように変更します。xml-conduitの独自セットアップはdoctest用なので、ライブラリはCabalの標準手順でビルドします。このレシピはオプションのHTTPサーバーを無効にし、文書変換・Lua・外部フィルターを有効にしています。ワークフローは生成した実行ファイルをWindowsで動かし、Markdown→DOCX→Markdownと外部JSONフィルターを確認します。[クロスビルド手順](native-build.sh) · [固定ソースの変更](hackage-arm64.py) · [実行履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/pandoc-native.yml)

Linux ARM64上のGHC 9.14.1.20260916からWindows用のPandoc 3.14全体をクロスコンパイルできました。生成した `pandoc.exe` は247,556,096バイトで、PEのマシンタイプは `0xaa64`、SHA-256は `2de18dc9bcfd31e35ea92daa8352af0d4acdb66b1341ebe7f5f2b68daf8cba9d` です。インポート表にあるのはWindowsのシステムDLLとUniversal CRTのAPIです。Windows 11 ARM64ランナーでLua 5.4の組み込みを確認し、Markdown→DOCX→Markdownの往復と外部JSONフィルターの実行に成功しました。別の試験では埋め込みデータ全248件が原本と一致しました。クロスコンパイル版の実行ファイルはCIアーティファクトに保存しています。[クロスビルド全体](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426) · [Windowsでの文書変換とフィルター試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426/job/142076622200) · [リソース照合](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46479147426/job/142076621632)
