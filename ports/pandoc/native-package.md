# Native Pandoc 3.14 for Windows ARM64

The release command packages a real `pandoc.exe` from Cabal's Windows AArch64 plan. It accepts the Windows builder's `output/pandoc.exe` and `output/build-plan.json` or the cross builder's `native-evidence/app/pandoc.exe` and `native-evidence/plan.json`. The producer must supply the materials listed below from the **same successful build**. A resource probe, compiler smoke test or WebAssembly launcher is insufficient. Python 3.9+ is required.

### Build and check a ZIP

For a repository checkout run these commands from `ports/pandoc/` and pass the path to the producer’s evidence directory as `output`. Run the collector where the successful build's Cabal cache is available. It copies the tarballs and exactly revised package descriptions whose SHA-256 values appear in the plan. The collector reads historical revisions from `01-index.tar` or `01-index.tar.gz` when necessary. It reports missing and mismatched cache entries and can be rerun after filling the cache.

```sh
python package-native.py collect-hackage output --cache /path/to/packages/hackage.haskell.org
python package-native.py audit output
python package-native.py pack output pandoc-3.14-windows-arm64.zip
python package-native.py check pandoc-3.14-windows-arm64.zip
```

`audit` checks source provenance and recursively inspects ordinary and delay-loaded PE imports. Supply matching private DLLs from the build in `output/runtime/` or next to the executable. Unknown imports, conflicting names and x64 binaries cause an error. `pack` and `check` require native Windows ARM64. They exercise the executable with system and packaged libraries, an empty user data directory, and Python for an external JSON filter. They require the exact 3.14 version, a Markdown → DOCX → text round trip and a visible change from the external filter. ZIP creation verifies the extracted contents before installation at the requested output path. Imports resolved dynamically by application code outside the import tables require scenario-specific acceptance tests.

### Source inputs

Create a release-only `output/source/` tree. Copy the following from the build environment.

| Material | Contents |
| --- | --- |
| `pandoc-3.14.tar.gz` | The original upstream tarball at commit `3dde36a9ddd68b8677397d9c59c891d9b8763b89`. The command verifies SHA-256 `7af064b201d137217032419806a8953afaa946dbee87db9d6f15b2ef0773ea0b`. |
| `local/` | The actual source trees used for every Cabal local package, with generated resource modules, patches, project constraints and local package layout preserved. Supply source-only copies. Omit `.git`, compiler output and caches. |
| `hackage/` | For each registry package in the plan, `NAME-VERSION.tar.gz` and `NAME-VERSION.cabal`, produced by `collect-hackage`. The packager reads attribution and declared license files from each archive. |
| Toolchain and extra components | Corresponding source archives plus notices for pre-existing GHC/RTS libraries, bundled private DLLs and other statically incorporated C or C++ code outside the Hackage tarballs. Keep the exact GHC revision, submodule source, port patches and compiler/runtime notices. An archive can supply several components. |
| Build recipe | The build's shell, PowerShell or Python entry point, any helper scripts and supporting configuration. The recipe must work with the documented toolchain and bundled source without network access. |
| `materials.json` | The producer's build receipt with hashes captured from the build inputs, application and plan. Paths are relative to `output/source/`. |

`materials.json` has these fields. Package keys use the exact `name-version` from Cabal. DLL keys are lowercase filenames.

| Field | Value |
| --- | --- |
| `exe-sha256`, `plan-sha256`, `compiler-id` | SHA-256 of the build's executable and exact plan file, and the plan's compiler identity. |
| `local` | Map every planned local package to the directory containing its `.cabal` file. For example, `pandoc-cli-3.14` maps to `local/pandoc/pandoc-cli`. |
| `local-roots`, `tree-sha256` | Map each local package to its complete project source root. Map each root to the output of `python package-native.py tree-sha256 PATH`. Packages in the Pandoc repository can share `local/pandoc`. |
| `components` | Array of objects. Each has `provides` (package IDs or private DLL filenames), `source` (tar archive), `sha256`, `source-members` (actual source file paths inside the archive), and `notices` (paths to license/attribution files). Record additional linked native components known to the builder here. |
| `offline-rebuild`, `build-files` | The offline entry point and a map of build input paths to SHA-256, including that entry point, scripts, patches and build configuration. |
| `extra-notices`, `local-notices` | Optional maps of package ID to arrays of notice paths. Use these for archives missing their upstream license files or in-tree packages covered by their root notice. |

For the direct Windows GHC build, copy the supplied `offline-native-rebuild.py` to `source/` and select it as `offline-rebuild`. Add `cabal-version` and the exact `native-cabal-options` from the real build (for example, `["--disable-optimization", "-j4"]`). This recipe uses the original project files, the recorded compiler and Cabal versions, an empty Cabal directory and verified local sources. Preserve the sibling paths referenced by `cabal.project.local` (for example, `local/pandoc`, `local/hsc2hs` and the patched package trees). For a cross build supply its corresponding working recipe and linker settings.

Archive checks verify the submitted source manifest and declared source members. Only an actual successful rebuild verifies that the supplied toolchain and recipe can reproduce a working executable.

### Capture a producing Windows runner

The direct Windows builder retains its working source trees, package cache and original archives under `C:\p`. Run these steps after its Cabal command. The capture reads the actual local packages from the build plan, including every patched sibling directory, records source tree hashes, copies the builder and its patch files, and hashes its executable and linker outputs. A run stopped before the executable was built can still capture its inputs. The completion and packaging steps require the executable.

```powershell
python package-tools/ports/pandoc/capture-native.py capture C:\p output ports/pandoc-win-native evidence --log native-build.log
python package-tools/ports/pandoc/capture-native.py complete C:\p evidence
python package-tools/ports/pandoc/package-native.py pack evidence pandoc-3.14-windows-arm64.zip
```

Archive the capture before completing it so a source mirror outage can be recovered independently of the build. `complete` fills any unused solver tarballs missing from the Cabal cache using their planned hashes, then verifies the exact Cabal revisions, native library source archives and DLL closure. The archived offline rebuild uses the producing GHC, Cabal, original package flags and local patches.

### Native GHC libraries and runtime sources

For the native Windows GHC 10.1.20261114 build, use the successful build's plan and the original bindist package database. The command selects pre-existing libraries by following Cabal library edges from `pandoc-cli:exe:pandoc`. It also handles packages that record a separate custom setup component. Other components of the solver plan stay available for the offline build. The selection records their IDs separately. The compiler, Cabal, Haddock and build-tool executables are toolchain prerequisites.

```sh
python package-native.py collect-ghc output --package-db /path/to/ghc/lib/package.conf.d --cache /path/to/source-cache --download
```

Use the directory of `.conf` files from the original bindist or the matching installation. The lock records their individual SHA-256 values. The collector downloads only missing source archives. Omit `--download` to use a populated cache offline. `source/ghc/selection.json` and the fixed registrations, sources and copyright notices are included automatically. Other prebuilt compilers require their own source receipts in `materials.json`.

The fixed lock covers the 47 registrations in the [Windows compiler prerelease](https://github.com/meop/ghc-windows-aarch64/releases/tag/ghc-10.1.20261114-02693d8b17). Its published source archive is the composite GHC commit `02693d8b177c0c91758c2985ada1477361d4b808`. For submodules the lock follows the [published base commit](https://github.com/ghc/ghc/tree/13408a2b593d9c1831ea82faf2f5321d4b7215d8/libraries) and the changes described by the publisher. The composite archive omits submodule objects. The [Windows support merge request](https://gitlab.haskell.org/ghc/ghc/-/merge_requests/16979) has no changed gitlinks in the inspected diff. The source archives for the 27 installed submodules carry their individual commit IDs. The publisher's matching tests archive contains 43 nonempty files under two of these submodules, array and stm. All 43 match the pinned sources byte for byte. The sources displayed in the bindist’s Haddock documentation match 658 complete Haskell modules across 26 submodules after normalizing line endings and trimming outside whitespace. The remaining C package, libffi-clib, has a byte-identical AArch64 `ffitarget.h` in the bindist and source. Its license notices are preserved in the upstream C and assembly sources. These checks corroborate the base-tree pins.

The supplemental runtime sources cover MinGW-w64 `03d8a40f57649fbb773f1cdbe3a760f5e0943e76` and LLVM 19.1.7 compiler-rt, libc++, libc++abi and libunwind. These are the revisions used by the bundled [llvm-mingw toolchain](https://github.com/mstorsjo/llvm-mingw/tree/20250114). Source coverage includes the runtime alternatives present in that toolchain. Cabal's unit graph identifies libraries available to the linker. The producing linker’s map identifies input objects. LLVM-MinGW can omit the archive name for those objects. Use `-optl-Wl,--verbose` for the final executable link to identify the archive and selected member. Run `python package-native.py collect-link output --log final-link.log` with that link’s isolated log to record the archive/member pairs. Omit `--log` for an object-only summary. Record the resulting `pandoc-link-inputs.json` SHA-256 in `materials.json` under `link-inputs-sha256`. Preserve `output/pandoc-link.map` and its SHA-256 in `materials.json` under `link-map-sha256`. Review the map for additional native inputs and list their source and notices in `components`. The archive reader verifies the hash, and the distributor can inspect the map alongside the executable's PE import audit.

### Japanese Lua filter filenames on Windows

Release `pandoc-native-3.14-arm64.2` enables UTF-8 in the Windows executable’s application manifest. The post-link receipt records the unmodified linker output and the final EXE by SHA-256. The source kit contains the exact manifest utility, its receipt, the original Cabal plan and linker map. The producer verifies that all non-resource PE sections still have the same contents and virtual addresses. It also validates the COFF symbol and string table bounds and preserves their complete bytes, including the trailing linker overlay. Their SHA-256 values appear in `source/materials.json` under `post-link-coff`. An offline rebuild applies the same manifest operation after linking.

To reproduce this release update from its published predecessor, run the following from the repository on Windows ARM64. The command checks the SHA-256 of release `.1` before applying the utility in a temporary directory. Both archive checks exercise a Lua filter called `変換.lua` inside a Japanese directory with a space, read a Japanese filename through Lua and verify the converted Japanese text.

```powershell
python ports/pandoc/package-native.py revise-utf8 original/pandoc-3.14-windows-arm64.zip ports/pandoc-win-native/utf8-manifest.py revised/pandoc-3.14-windows-arm64.zip
```

### Rebuild an extracted package

Run `python package-native.py rebuild . ../rebuilt-pandoc.exe` from the extracted package with its documented compiler installed. This explicitly executes the provided recipe. The tool copies the source kit into a temporary build directory and expands every verified Hackage tarball, replacing its package description with the exact revision in the plan. The recipe receives three arguments in this order: source kit directory, expanded Hackage package directory, and fresh output executable path. It should use these local packages with Cabal's `--offline` mode and the same compiler, flags and local patches as the producing build. Run it with networking disabled to verify a fully offline rebuild. The command requires a fresh ARM64 PE and exercises it on native Windows. On a cross-build host, transfer the resulting executable to Windows for acceptance. To prepare just the component trees, use `python package-native.py unpack-hackage . ../packages`.

## 日本語

Windows ARM64向けのネイティブPandoc 3.14を配布する手順です。Windows直接ビルドの `output/pandoc.exe` と `output/build-plan.json`、またはクロスビルドの `native-evidence/app/pandoc.exe` と `native-evidence/plan.json` を入力にします。同じ成功ビルドから実行ファイル・ソース・ライセンスを揃えてください。リソース検査用のEXEやWASM版だけでは配布ZIPは作成されません。Python 3.9以降を使用します。

上のコマンド例の1行目でCabalキャッシュから全依存のtarと改訂済みの `.cabal` を収集します。2行目は固定ハッシュ、ローカルソース、ライセンス、通常・遅延ロード双方のDLL依存を調べます。ビルドと一致する追加DLLは `runtime/` またはEXEと同じディレクトリに置きます。動的に名前を組み立てて読み込むライブラリには、その機能を使う別の検査が必要です。

3・4行目はWindows ARM64で実行します。バージョン3.14、空のユーザーデータディレクトリでのDOCX往復、外部JSONフィルターによる変換結果を検査します。ZIPを展開し、全ファイルのSHA-256、ライセンス、実行結果を確認します。全検査が通ると配布用のZIPが生成されます。

`source/` には固定済みの上流tar、パッチと生成リソースを反映したローカルツリー、Hackageソース、GHC付属ライブラリ・追加DLLなどの対応ソースとライセンス、オフライン再ビルド手順を収録します。上表の `materials.json` で実ビルドのEXE・plan・ソース・手順のハッシュ、コンパイラ、対応するパッケージ名とDLL名を関連付けます。複数のGHC付属パッケージは、必要なソースを含む同一アーカイブを利用できます。

Windows直接ビルドでは、付属の `offline-native-rebuild.py` を `source/` にコピーし、`offline-rebuild` に指定できます。`cabal-version` と実ビルドの `native-cabal-options` も記録します。元のCabalプロジェクトと追加パッケージの相対配置を保持してください。クロスビルドでは使用したリンカー設定を含む専用レシピを指定します。

展開先で `python package-native.py rebuild . ../rebuilt-pandoc.exe` を実行すると、原本の一時コピーと改訂済みのHackage依存を使い、同梱レシピを起動します。レシピの3引数はソースキット、展開したHackage依存、出力EXEです。指定コンパイラを用意し、ネットワークを無効にして再ビルドを検証してください。Windows上では生成物の実行も検証し、クロス環境ではWindows ARM64での受け入れ試験を別に行います。ソースと手順が揃ったことと、実際に再ビルドできたことは個別に記録します。

### WindowsネイティブGHCの依存と対応ソース

上記の `collect-ghc` に、実ビルドのplan、GHC 10.1.20261114の配布物から取得した `.conf` ディレクトリ、ソースキャッシュを指定します。配布物に登録された47ライブラリを固定ソースへ照合できます。ツールはPandocの実行コンポーネントからCabalのライブラリ依存をたどり、対象だけを選択します。Cabal、GHC、Haddockなどのビルド用実行ファイルは別途用意します。キャッシュにすべて揃っていれば `--download` を省略してオフラインで収集できます。

GHC本体は配布元の複合コミットに対応するソースアーカイブを使います。サブモジュールは公開された基準コミットのgitlinkと配布者の変更説明に基づいて固定し、27アーカイブのコミットを個別に照合しました。配布テストに含まれるarrayとstmの43ファイルは固定ソースと完全に一致しています。配布コンパイラ付属のHaddockに表示されるソースと固定ソースを照合し、26サブモジュール・658のHaskellモジュールで改行・両端空白を正規化した全文が一致しました。残るCライブラリlibffi-clibでは、同梱AArch64ヘッダーがバイト単位で一致しました。これらは基準コミットから特定したgitlinkを裏づける照合結果です。

追加のランタイム資料には、固定版MinGW-w64とLLVMのcompiler-rt、libc++、libc++abi、libunwindの対応ソースを含みます。各オブジェクトの実際の採用状況は、成功したビルドで取得した `pandoc-link.map` で確認してください。MinGWのmapはオブジェクト名を表示し、所属アーカイブを省略することがあります。最終リンクで `-optl-Wl,--verbose` を併用し、そのリンクだけのログで `collect-link output --log final-link.log` を実行するとアーカイブとメンバーの組も記録できます。生成した `pandoc-link-inputs.json` のハッシュは `link-inputs-sha256` に記録します。mapをEXEとともに入力し、`materials.json` の `link-map-sha256` にSHA-256を記録します。mapに他のネイティブライブラリが現れた場合は、そのソースと著作権表示を `components` に登録してください。

Windowsの直接ビルドを取得するには、上の `capture` で実ランナーの `C:\p`、ビルド出力、ビルドスクリプト、ログを渡します。各ローカル依存の実際の修正後ソースと設定、元資料を記録します。生成したevidenceを保存し、`complete` で固定ソースとライセンスを収集してから `pack` でWindows上の配布ZIPを検証します。ビルド失敗時にも調査用のローカルソースを取り出せます。

### 日本語名のLuaフィルター

`.2` はWindowsのアプリケーションマニフェストでUTF-8を有効にします。修正前後のEXEのSHA-256、固定されたマニフェスト処理、元のビルド計画とリンクマップを同梱します。配布時はリソース以外のPEセクションの内容と仮想アドレス、COFFシンボル表・文字列表の位置と内容、最終セクション以降の領域全体を照合します。シンボル表・文字列表・末尾領域のSHA-256は `source/materials.json` の `post-link-coff` に記録します。オフライン再ビルドもリンク後に同じツールを適用します。上記の `revise-utf8` はSHA-256が一致する公開済み `.1` ZIPを一時展開し、修正版を新しい出力先へ作成します。展開後のテストでは `資料 フォルダー/変換.lua` を実行し、そのLuaから `設定用.txt` を読み、`変換結果.txt` の日本語が一致することを確認します。
