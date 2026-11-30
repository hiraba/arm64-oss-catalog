# SLADE 3.3.2 Windows ARM64 dependency sources

[日本語](#日本語)

The companion source ZIP contains the editor sources, ARM64 patch, triplet, upstream libraries and build recipes for the Windows package. Its inventory lists source URLs, versions, enabled vcpkg features, archive digests, and vcpkg recipe tree IDs. The package list describes everything installed during configuration. It includes header-only and build-time packages as well as libraries. [Inventory](sources.json) · [Catalog build](https://github.com/hiraba/arm64-oss-catalog/blob/ad7fafdb21bc09cc5808dbd171c3ee2342fd4558/.github/workflows/slade-arm64.yml) · [vcpkg baseline](https://github.com/microsoft/vcpkg/tree/23b8a8e7409c2d6346114a88e834165bde79a51c)

| Bundle path | Contents |
| --- | --- |
| `SLADE-3.3.2-source.tar.gz`, `rebuild/` | Editor revision `e08b4a7`, its vendored code, ARM64 source patch, vcpkg triplet, and the original CI build configuration |
| `vcpkg-downloads/` | The 22 target-port source archives and the build-host Yasm sources, in vcpkg’s cache naming convention. Their SHA-512 hashes match the port recipes. |
| `vcpkg-ports/` | All 25 resolved port directories, including patches, manifests, CMake helpers and the two host-only vcpkg CMake ports |
| `cmake-sources/` | wxWidgets 3.3.4 official source distribution with third-party sources, marovira/lua 5.5.1, nlohmann/json 3.12.0, and md4c 0.6.0 |
| `licenses/` | License texts and notices copied from source archives. Full originals, further embedded notices, and file-specific terms remain in the archives. |

**Audio dependencies.** FluidSynth 2.6.1 and mpg123 1.33.7 (vcpkg port revision 1) include their full sources and vcpkg patches. The editor tree includes libdrawtext and its LGPL texts. FluidSynth’s optional `sndfile` feature was disabled, and this SFML configuration uses dr_libs, FLAC and Vorbis. libsndfile is absent from the resolved build. [FluidSynth recipe](https://github.com/microsoft/vcpkg/blob/23b8a8e7409c2d6346114a88e834165bde79a51c/ports/fluidsynth/portfile.cmake) · [SFML dependencies](https://github.com/microsoft/vcpkg/blob/23b8a8e7409c2d6346114a88e834165bde79a51c/ports/sfml/vcpkg.json)

## Rebuild the editor

Extract the companion ZIP. Open a Visual Studio 2026 ARM64 developer shell with the MSVC C++ workload, Windows SDK, Git, PowerShell and CMake 3.30 or later. From the extracted directory, give the script a short, new working path. It verifies the manifest, expands the editor and CMake inputs, applies the ARM64 patch, prepares a source cache, configures the static ARM64 target, and builds Release. It prints the paths to `SLADE.exe` and `slade.pk3`.

```powershell
.\rebuild.ps1 -WorkDir C:\slade-build
```

The script fetches the pinned vcpkg repository and bootstraps its tools. Network access is needed for registry objects and host tools such as Python. The CI configuration under `rebuild/` records the original build using the runner’s installed vcpkg and CMake FetchContent. This replay uses the fixed registry checkout and local copies of the CMake inputs. The Windows compiler and SDK are supplied by Microsoft. Rebuilding regenerates object files and permits relinking with changed library sources. The archive hashes certify the included inputs. Compiler and tool versions can affect executable bytes.

## 日本語

対応ソースZIPには、Windows ARM64版SLADEを再ビルドするためのエディター本体、ARM64用パッチ、依存ライブラリ、vcpkgのレシピが入っています。取得元、版、使用機能、ハッシュ、レシピのGitツリーIDは一覧で確認できます。一覧には構成時に導入したヘッダーとビルド専用ツールも含みます。[依存一覧](sources.json) · [元のCI設定](https://github.com/hiraba/arm64-oss-catalog/blob/ad7fafdb21bc09cc5808dbd171c3ee2342fd4558/.github/workflows/slade-arm64.yml) · [固定vcpkgレジストリ](https://github.com/microsoft/vcpkg/tree/23b8a8e7409c2d6346114a88e834165bde79a51c)

| ZIP内のパス | 収録内容 |
| --- | --- |
| `SLADE-3.3.2-source.tar.gz`、`rebuild/` | エディターのコミット `e08b4a7`、内蔵ソース、ARM64パッチ、vcpkgトリプレット、元のCI設定 |
| `vcpkg-downloads/` | ターゲット用22件とビルドホスト用Yasmの配布ソース。vcpkgに合うキャッシュ名を使い、レシピのSHA-512と照合済み |
| `vcpkg-ports/` | ホスト専用のCMake用2件を含む全25ポートのレシピ、パッチ、マニフェスト、補助ファイル |
| `cmake-sources/` | 外部ソースを含むwxWidgets公式ソース3.3.4、marovira/lua 5.5.1、nlohmann/json 3.12.0、md4c 0.6.0 |
| `licenses/` | 各ソースから抽出したライセンス・著作権表示。内蔵コードの個別表記は元のアーカイブでも参照可能 |

**音声ライブラリ。** FluidSynth 2.6.1とmpg123 1.33.7（vcpkgポート改訂1）には元ソースと適用パッチを収録しました。エディター本体のソースにはlibdrawtextとLGPL文書も含まれます。このビルドではFluidSynthの `sndfile` 機能は無効で、SFMLはdr_libs、FLAC、Vorbisを利用します。libsndfileは解決済みの依存一覧に含まれていません。[FluidSynthのレシピ](https://github.com/microsoft/vcpkg/blob/23b8a8e7409c2d6346114a88e834165bde79a51c/ports/fluidsynth/portfile.cmake) · [SFMLの依存設定](https://github.com/microsoft/vcpkg/blob/23b8a8e7409c2d6346114a88e834165bde79a51c/ports/sfml/vcpkg.json)

### 再ビルド

ZIPを展開し、MSVC C++、Windows SDK、Git、PowerShell、CMake 3.30以降を利用できるVisual Studio 2026のARM64開発者シェルで上記コマンドを実行します。短い未使用の作業パスを指定してください。スクリプトはハッシュを照合し、ソースを展開してパッチを適用し、ARM64静的リンクのRelease構成でエディターをビルドします。最後に `SLADE.exe` と `slade.pk3` の場所を表示します。

固定したvcpkgコミットとレジストリのGitオブジェクト、Python等のホストツールを取得するためネットワークを使用します。元のCI設定は `rebuild/` にあります。再ビルド手順は固定レジストリと同梱のCMake入力を使用します。コンパイラーとSDKはMicrosoftから導入してください。依存ソースを変更する場合もエディター全体のオブジェクトを再生成してリンクできます。入力ソースのハッシュを記録しており、実行ファイルのバイト列はツールチェーンの版により変わることがあります。
