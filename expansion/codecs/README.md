# ARM64 compression and lossless audio tools

[日本語](#日本語)

| Tool | Programs | Official Windows downloads inspected on 2026-12-01 |
| --- | --- | --- |
| LZ4 1.11.1 | `lz4` compresses files and restores them from LZ4 frames | The win32 and win64 archives contain x86 and x86-64 executables. [Upstream release](https://github.com/lz4/lz4/releases/tag/v1.11.1) · [Pinned source](https://github.com/lz4/lz4/tree/aa4647fad575d01a874aaaadcdbe8e6a40e072f5) |
| WavPack 5.9.0 | `wavpack`, `wvunpack`, `wvgain` and `wvtag` encode audio, restore samples and manage gain or tags | All four command-line archives and both DLLs use x86 or x86-64. [Upstream release](https://github.com/dbry/WavPack/releases/tag/5.9.0) · [Pinned source](https://github.com/dbry/WavPack/tree/5803634a030e2a11dba602ba057b89cc34486c67) |
| FLAC 1.5.0 | `flac` and `metaflac` encode, decode and tag FLAC streams. Ogg FLAC uses the bundled static libogg 1.3.6 | The Win32 and Win64 folders in the upstream ZIP contain x86 and x86-64 binaries. [Upstream release](https://github.com/xiph/flac/releases/tag/1.5.0) · [Pinned source](https://github.com/xiph/flac/tree/1507800de4b70e21be71f38caa0d9079d0bc6e45) · [libogg 1.3.6](https://github.com/xiph/ogg/tree/be05b13e98b048f0b5a0f5fa8ce514d56db5f822) |

MSYS2 also publishes Windows ARM64 packages for these projects, and Homebrew publishes Apple Silicon bottles. This catalog builds the official sources into standalone CLI packages. [LZ4 on MSYS2](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-lz4) · [WavPack on MSYS2](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-wavpack) · [FLAC on MSYS2](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-flac) · [Homebrew LZ4](https://formulae.brew.sh/formula/lz4) · [Homebrew WavPack](https://formulae.brew.sh/formula/wavpack) · [Homebrew FLAC](https://formulae.brew.sh/formula/flac)

Extract the package for your OS, open a terminal in the extracted directory and run the tool. For example, use `./lz4 input.bin output.lz4`, `./wavpack input.wav -o output.wv` or `./flac input.wav -o output.flac`. In Windows PowerShell use `.\lz4.exe`, `.\wavpack.exe` or `.\flac.exe` with the same arguments.

### Build and test

Use native ARM64 Python 3, Clang, CMake, Ninja and curl on Apple Silicon or in an MSYS2 CLANGARM64 shell on Windows. On macOS the Xcode command-line tools provide Clang. On Windows use MSYS2's native ARM64 variants of Python, Clang, CMake and Ninja. From the catalog root, choose `lz4`, `wavpack` or `flac` and provide a new or empty output directory.

```sh
python3 expansion/codecs/build.py flac ./out/flac
python3 expansion/codecs/build.py flac ./out/flac --check-only
```

The build downloads upstream source archives, verifies SHA-256 and tests the packaged CLI. The LZ4 test restores each input byte. The audio tests restore 48,000 stereo PCM frames and check tags. FLAC also restores audio from an Ogg FLAC stream. To rebuild offline from an extracted package, run `python3 source/build.py flac ../flac-rebuilt` using the same project ID. The package includes the source archives, recipe, tests and upstream license texts. The catalog recipe uses MIT. LZ4's CLI uses GPL-2.0-or-later and its library uses BSD-2-Clause. WavPack uses BSD-3-Clause. FLAC's CLI uses the GPL, and libFLAC and libogg use BSD-style licenses. See the included `licenses/` directory and source notices.

## 日本語

| ツール | 用途 | 2026年12月1日に確認した公式Windows配布物 |
| --- | --- | --- |
| LZ4 1.11.1 | `lz4` でファイルをLZ4フレームに圧縮・展開 | win32・win64の各ZIPにはx86・x86-64の実行ファイルが入っています。[公式配布](https://github.com/lz4/lz4/releases/tag/v1.11.1) · [固定ソース](https://github.com/lz4/lz4/tree/aa4647fad575d01a874aaaadcdbe8e6a40e072f5) |
| WavPack 5.9.0 | `wavpack`、`wvunpack`、`wvgain`、`wvtag` で音声の圧縮・復元、音量・タグの管理 | 公式CLIの4アーカイブと2種類のDLLはx86・x86-64用です。[公式配布](https://github.com/dbry/WavPack/releases/tag/5.9.0) · [固定ソース](https://github.com/dbry/WavPack/tree/5803634a030e2a11dba602ba057b89cc34486c67) |
| FLAC 1.5.0 | `flac`、`metaflac` でFLACの圧縮・展開・タグ編集。libogg 1.3.6を静的リンクしてOgg FLACにも対応 | 公式ZIP内のWin32・Win64フォルダーにはx86・x86-64バイナリが入っています。[公式配布](https://github.com/xiph/flac/releases/tag/1.5.0) · [固定ソース](https://github.com/xiph/flac/tree/1507800de4b70e21be71f38caa0d9079d0bc6e45) · [libogg 1.3.6](https://github.com/xiph/ogg/tree/be05b13e98b048f0b5a0f5fa8ce514d56db5f822) |

MSYS2には3件のWindows ARM64パッケージがあり、HomebrewもApple Silicon版を配布しています。カタログでは公式ソースから単体で実行できるCLIをビルドします。[MSYS2版LZ4](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-lz4) · [MSYS2版WavPack](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-wavpack) · [MSYS2版FLAC](https://packages.msys2.org/packages/mingw-w64-clang-aarch64-flac) · [Homebrew版LZ4](https://formulae.brew.sh/formula/lz4) · [Homebrew版WavPack](https://formulae.brew.sh/formula/wavpack) · [Homebrew版FLAC](https://formulae.brew.sh/formula/flac)

OSに合う配布物を展開し、そのフォルダーでターミナルを開きます。例は `./lz4 input.bin output.lz4`、`./wavpack input.wav -o output.wv`、`./flac input.wav -o output.flac` です。WindowsのPowerShellでは実行名をそれぞれ `.\lz4.exe`、`.\wavpack.exe`、`.\flac.exe` とします。

### ビルドと検証

Apple SiliconのMac、またはWindowsのMSYS2 CLANGARM64環境で、ネイティブARM64のPython 3、Clang、CMake、Ninja、curlを使います。MacのClangはXcodeコマンドラインツールに含まれます。WindowsではPython・Clang・CMake・NinjaにMSYS2のARM64版を使用します。カタログのルートから `lz4`、`wavpack`、`flac` のどれかと、新規または空の出力フォルダーを指定します。

```sh
python3 expansion/codecs/build.py flac ./out/flac
python3 expansion/codecs/build.py flac ./out/flac --check-only
```

ビルド時に公式ソースのSHA-256を照合し、生成したCLIを実行します。LZ4では展開後のバイト列、音声ではステレオPCM 48,000フレームとタグを照合します。FLACではOgg FLACからの復元も検証します。配布物を展開した場所から `python3 source/build.py flac ../flac-rebuilt` のように同じIDで指定すると、同梱ソースからオフラインで再ビルドできます。配布物にはソース、ビルド手順、テスト、上流のライセンスを収録しています。移植用レシピはMIT、LZ4のCLIはGPL-2.0-or-later、ライブラリはBSD-2-Clause、WavPackはBSD-3-Clauseです。FLACのCLIはGPL、libFLACとliboggはBSD系ライセンスです。詳細は `licenses/` と各ソースの著作権表示に記載しています。
