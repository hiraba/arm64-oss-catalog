# ARM64 image tools

These community builds target Apple Silicon macOS and Windows on Arm. Each package contains the native tools in `bin/`, upstream notices in `licenses/`, and the exact source archives, SHA-256 pins and build recipes in `source/`.

| ID | Windows distribution inspected | Packaged commands |
| --- | --- | --- |
| `optipng` | The [OptiPNG download page](https://optipng.sourceforge.net/) lists Win32 and Win64 for 7.9.1. The Win64 executable has the AMD64 PE machine type. | `optipng` compresses PNG images losslessly. |
| `jpegoptim` | The [1.5.6 release](https://github.com/tjko/jpegoptim/releases/tag/v1.5.6) publishes an x64 Windows ZIP. Its executable has the AMD64 PE machine type. | `jpegoptim` optimizes JPEGs and strips metadata. This build uses libjpeg-turbo 3.2.1. |
| `webp` | [Google's WebP download page](https://developers.google.com/speed/webp/docs/precompiled) lists Windows x64 and an existing Mac ARM64 package. Version 1.6.0 Windows tools have the AMD64 PE machine type. | `cwebp`, `dwebp`, `img2webp`, `webpmux`, `webpinfo` encode, decode, animate and inspect images. PNG and JPEG adapters are linked statically. The optional GIF/TIFF libraries and graphical viewer are omitted. |

### Run or rebuild

Unpack the archive and run the executable from `bin/`. Examples include `bin/optipng image.png`, `bin/jpegoptim image.jpg` and `bin/cwebp -lossless image.png -o image.webp`. OptiPNG and JPEGoptim update their input by default. On Windows, the filenames end in `.exe`.

Use native ARM64 Python 3.9+, Clang, CMake and Ninja to rebuild. On macOS, install the Xcode command line tools. On Windows, use the MSYS2 CLANGARM64 packages for Python, Clang, CMake and Ninja. From an extracted package, replace `webp` below with its ID. The first command tests existing binaries offline. The second builds into a new or empty directory using the included source archives. For a repository checkout use `expansion/media/build.py` instead, with curl available for downloading the initial archives.

```sh
python3 source/build.py webp . --check-only
python3 source/build.py webp ../rebuilt-webp
```

The checks inspect executable headers and dynamic dependencies. They verify PNG compression and exact RGB values, JPEG comment removal and decoded grayscale coefficients, or lossless WebP pixels, JPEG input, XMP and animation containers. Distribution terms are in each component's upstream notices. JPEGoptim is GPL-3.0-or-later. This software is based in part on the work of the Independent JPEG Group.

## 日本語

Apple Silicon搭載MacとWindows on Arm向けのコミュニティビルドです。各アーカイブの `bin/` に実行ファイル、`licenses/` に上流のライセンス、`source/` に固定した全ソース、SHA-256、再ビルド用スクリプトがあります。

| ID | Windows公式配布の確認結果 | 用途 |
| --- | --- | --- |
| `optipng` | [公式配布ページ](https://optipng.sourceforge.net/)では7.9.1のWin32版とWin64版を掲載しています。Win64版のPEヘッダーはAMD64でした。 | `optipng` で画素を維持してPNGを圧縮できます。 |
| `jpegoptim` | [公式リリース1.5.6](https://github.com/tjko/jpegoptim/releases/tag/v1.5.6)のWindows用ZIPはx64版で、実行ファイルのPEヘッダーもAMD64でした。 | `jpegoptim` でJPEGを最適化し、メタデータを削除できます。libjpeg-turbo 3.2.1を使用します。 |
| `webp` | [Googleの配布ページ](https://developers.google.com/speed/webp/docs/precompiled)にはWindows x64版と既存のMac ARM64版があります。1.6.0のWindows用コマンドはAMD64でした。 | `cwebp`、`dwebp`、`img2webp`、`webpmux`、`webpinfo` で画像の変換・アニメーション作成・検査ができます。PNGとJPEGのライブラリは静的リンクし、GIF/TIFF用の追加ライブラリとGUIビューアーは省いています。 |

### 実行・再ビルド

展開後、`bin/` のコマンドを実行します。例は `bin/optipng image.png`、`bin/jpegoptim image.jpg`、`bin/cwebp -lossless image.png -o image.webp` です。OptiPNGとJPEGoptimは標準設定で入力を更新します。Windowsでのファイル名には `.exe` が付きます。

再ビルドにはARM64ネイティブのPython 3.9以降、Clang、CMake、Ninjaを使います。macOSはXcode Command Line Tools、WindowsはMSYS2 CLANGARM64の各パッケージが必要です。展開先で、上の例にある `webp` を対象のIDに置き換えてください。1行目は既存バイナリのオフライン検証、2行目は同梱のソースから新規または空の出力先への再ビルドです。カタログのチェックアウトでは `expansion/media/build.py` を使用し、初回の取得にcurlを使います。

バイナリ形式と動的依存を確認し、PNG圧縮前後の画素一致、JPEGコメントの除去とグレースケールの係数、またはWebP可逆変換後の画素一致、JPEG入力、XMPの復元、アニメーションコンテナを検証します。再配布条件は同梱の各ライセンスをご覧ください。JPEGoptimはGPL-3.0-or-laterです。JPEG処理にはIndependent JPEG Groupの成果が含まれています。
