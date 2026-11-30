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

### Rebuild an extracted package

Run `python package-native.py rebuild . ../rebuilt-pandoc.exe` from the extracted package with its documented compiler installed. This explicitly executes the provided recipe. The tool copies the source kit into a temporary build directory and expands every verified Hackage tarball, replacing its package description with the exact revision in the plan. The recipe receives three arguments in this order: source kit directory, expanded Hackage package directory, and fresh output executable path. It should use these local packages with Cabal's `--offline` mode and the same compiler, flags and local patches as the producing build. Run it with networking disabled to verify a fully offline rebuild. The command requires a fresh ARM64 PE and exercises it on native Windows. On a cross-build host, transfer the resulting executable to Windows for acceptance. To prepare just the component trees, use `python package-native.py unpack-hackage . ../packages`.

## 日本語

Windows ARM64向けのネイティブPandoc 3.14を配布する手順です。Windows直接ビルドの `output/pandoc.exe` と `output/build-plan.json`、またはクロスビルドの `native-evidence/app/pandoc.exe` と `native-evidence/plan.json` を入力にします。同じ成功ビルドから実行ファイル・ソース・ライセンスを揃えてください。リソース検査用のEXEやWASM版だけでは配布ZIPは作成されません。Python 3.9以降を使用します。

上のコマンド例の1行目でCabalキャッシュから全依存のtarと改訂済みの `.cabal` を収集します。2行目は固定ハッシュ、ローカルソース、ライセンス、通常・遅延ロード双方のDLL依存を調べます。ビルドと一致する追加DLLは `runtime/` またはEXEと同じディレクトリに置きます。動的に名前を組み立てて読み込むライブラリには、その機能を使う別の検査が必要です。

3・4行目はWindows ARM64で実行します。バージョン3.14、空のユーザーデータディレクトリでのDOCX往復、外部JSONフィルターによる変換結果を検査します。ZIPを展開し、全ファイルのSHA-256、ライセンス、実行結果を確認します。全検査が通ると配布用のZIPが生成されます。

`source/` には固定済みの上流tar、パッチと生成リソースを反映したローカルツリー、Hackageソース、GHC付属ライブラリ・追加DLLなどの対応ソースとライセンス、オフライン再ビルド手順を収録します。上表の `materials.json` で実ビルドのEXE・plan・ソース・手順のハッシュ、コンパイラ、対応するパッケージ名とDLL名を関連付けます。複数のGHC付属パッケージは、必要なソースを含む同一アーカイブを利用できます。

Windows直接ビルドでは、付属の `offline-native-rebuild.py` を `source/` にコピーし、`offline-rebuild` に指定できます。`cabal-version` と実ビルドの `native-cabal-options` も記録します。元のCabalプロジェクトと追加パッケージの相対配置を保持してください。クロスビルドでは使用したリンカー設定を含む専用レシピを指定します。

展開先で `python package-native.py rebuild . ../rebuilt-pandoc.exe` を実行すると、原本の一時コピーと改訂済みのHackage依存を使い、同梱レシピを起動します。レシピの3引数はソースキット、展開したHackage依存、出力EXEです。指定コンパイラを用意し、ネットワークを無効にして再ビルドを検証してください。Windows上では生成物の実行も検証し、クロス環境ではWindows ARM64での受け入れ試験を別に行います。ソースと手順が揃ったことと、実際に再ビルドできたことは個別に記録します。
