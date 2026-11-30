# imgdataopt for ARM64

Convert opaque PNG and binary Netpbm images on Apple Silicon and Windows on Arm. imgdataopt looks for a smaller palette or bit depth while preserving the image dimensions and the colors of supported opaque inputs. It is a command-line tool originally written by Péter Szabó for pdfsizeopt. This fork adds native ARM64 builds and Windows Unicode filename support. [Upstream project](https://github.com/pts/imgdataopt) · [日本語](#日本語)

## Try the release candidate

Extract the ZIP for your platform. From the extracted directory, convert the included sample and inspect the result.

| Platform | Command |
| --- | --- |
| Apple Silicon, macOS 11 or later | `./imgdataopt example.ppm example.png` |
| Windows 11 on Arm, PowerShell | `.\imgdataopt.exe example.ppm example.png` |

Run the executable with `--help` for usage or `--version` to identify the port. The Mac build has a local ad-hoc signature. The Windows build has no Authenticode signature. Each ZIP includes its corresponding source in `source.tar.gz` and the Git revision in `SOURCE_COMMIT`. The release directory contains SHA-256 checksums for both ZIPs.

## Image support

Use lowercase output extensions such as `.png`, `.ppm`, `.pgm`, and `.pbm`. The tool accepts non-interlaced grayscale, indexed and RGB PNGs up to 8 bits per channel and binary P4/P5/P6 inputs in the format described in the upstream README. Alpha-channel and 16-bit PNGs are unsupported. Palette transparency, color profiles and other metadata are discarded. Some damaged image streams are recovered with warnings for pdfsizeopt compatibility. Use a separate output file when converting original images. [Upstream format and option details](README.txt)

## Build and test

From the source directory on macOS, with Xcode Command Line Tools and Python 3.8 or later:

```sh
make macos-arm64
python3 tests/verify.py dist/macos-arm64/imgdataopt
bash png_test/png_test.sh "$PWD/dist/macos-arm64/imgdataopt"
```

To cross-build the Windows executable on macOS, add the macOS UCRT LLVM-MinGW toolchain's `bin` directory to your PATH and run `make windows-arm64`. On Windows 11 on Arm run `python tests/verify.py dist/windows-arm64/imgdataopt.exe` from the source directory. The test checks all 40 upstream PNG fixtures against the author's Intel output, exercises a Unicode filename round trip, and checks CLI failure behavior. [LLVM-MinGW build used for this port](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261117)

## Prepare release archives

From a Git checkout on an Apple Silicon Mac with both toolchains available, run `./scripts/package.sh`. It builds the committed HEAD in a temporary directory, verifies both architecture headers and runs the Mac tests. It writes both ZIPs and `SHA256SUMS` under `release/<version>/`. From that directory verify the downloads with `shasum -a 256 -c SHA256SUMS`. The GitHub Actions workflow also runs the packaged Windows executable on a Windows ARM64 runner and checks it against the same reference outputs.

## License and provenance

The application is licensed under GPL-2.0-or-later. The ARM64 targets build the included zlib 1.4 sources. Historical targets and their original zlib sources are retained for upstream build compatibility. [License](LICENSE) · [Upstream revisions and third-party notices](NOTICE.md)

## 日本語

imgdataoptは不透明なPNGとバイナリNetpbm画像を変換するCLIです。元の幅・高さ・色を保てる範囲でパレットやビット深度を小さくします。Péter Szabóがpdfsizeopt用に開発したツールをもとに、Apple Silicon・Windows ARM64ビルドとWindowsでのUnicodeファイル名に対応させました。[移植元](https://github.com/pts/imgdataopt) · [検証記録](ARM64.md)

### 配布版を試す

OSに合うZIPを展開し、そのディレクトリでサンプルを変換します。

| 環境 | コマンド |
| --- | --- |
| Apple Silicon、macOS 11以降 | `./imgdataopt example.ppm example.png` |
| Windows 11 on Arm、PowerShell | `.\imgdataopt.exe example.ppm example.png` |

使い方は `--help`、バージョンは `--version` で表示できます。Mac版はアドホック署名付き、Windows版は未署名です。各ZIPに対応するソース `source.tar.gz` とGitリビジョン `SOURCE_COMMIT` を同梱しています。両ZIPのSHA-256は配布ページにあります。[配布候補版](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1)

### 対応画像

出力拡張子には `.png`、`.ppm`、`.pgm`、`.pbm` などの小文字を使います。入力は1チャンネル8ビットまでの非インターレースPNG（グレースケール、パレット、RGB）と、上流の仕様に合うバイナリP4・P5・P6です。アルファチャンネル付きPNGと16ビットPNGは対象外です。パレットの透明度、カラープロファイル、メタデータは失われます。pdfsizeoptとの互換性のため、一部の破損ストリームは警告を出して処理を続けます。元画像を扱うときは別の出力名を指定してください。[上流の形式・オプション解説](README.txt)

### ビルドとテスト

macOSにXcode Command Line ToolsとPython 3.8以降を用意し、このソースディレクトリで実行します。

```sh
make macos-arm64
python3 tests/verify.py dist/macos-arm64/imgdataopt
bash png_test/png_test.sh "$PWD/dist/macos-arm64/imgdataopt"
```

MacからWindows版を作るには、LLVM-MinGWのmacOS UCRT版の `bin` をPATHに追加して `make windows-arm64` を実行します。Windows 11 on Arm側での確認コマンドは `python tests/verify.py dist/windows-arm64/imgdataopt.exe` です。PNG 40枚の出力を作者のIntel版と照合し、Unicodeファイル名での往復変換とCLIのエラー処理を検証します。[使用したLLVM-MinGW](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261117)

### 配布ZIPを作成する

両ツールチェーンを用意したApple Silicon Macで、このディレクトリから `./scripts/package.sh` を実行します。コミット済みのHEADを一時ディレクトリでビルドし、両実行ファイルのCPUとMac版の動作を確認します。生成先は `release/<version>/` で、両ZIPと `SHA256SUMS` が入ります。生成先で `shasum -a 256 -c SHA256SUMS` を実行して照合できます。GitHub Actionsでは配布ZIP内のWindows版もARM64ランナーでテストします。

### ライセンスと出典

本体はGPL-2.0-or-laterです。ARM64版は同梱のzlib 1.4を使用します。従来のビルドターゲットと旧zlibソースも上流との互換性のために収録しています。[ライセンス](LICENSE) · [ソースと第三者ライブラリの表記](NOTICE.md)
