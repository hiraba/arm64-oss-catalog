# ARM64 builds and checks

[日本語](#日本語)

Each binary download is named for the project, upstream version and platform. Extract the archive before running a tool. Some tools install their commands in `bin/`. Each project has a matching source archive with the port recipes and notices. On macOS, install the Homebrew runtime libraries listed in `BUILD-INFO.txt`. Windows packages include the required DLLs for the core builds. The nine public archives were downloaded again and exercised on Apple Silicon and Windows ARM64. [Release files and hashes](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-arm64-rc1) · [Windows download test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446373201/job/141944787694) · [Optional vgmstream codecs](vgmstream/)

| Tool | Operation checked on native ARM64 |
| --- | --- |
| ww2ogg | Converted a generated Wwise Vorbis tone and compared the original Vorbis packet payloads by SHA-256. |
| Guetzli | Encoded a generated grayscale PNG and checked the JPEG frame dimensions. |
| maxcso | Compressed a synthetic disc image to CSO, decompressed it and compared every byte. |
| XLSX I/O | Converted CSV to XLSX and back and compared every cell. |
| binjgb | Ran a generated Game Boy program for two frames and compared images from the release and debug test runners. The archive also contains the emulator and debugger. |
| WABT | Assembled, validated and disassembled a WebAssembly module, then interpreted its exported function and checked it returned 42. |
| rFXGen | Rendered a generated preset to a 22,050 Hz WAV and checked that it contained a signal. The binary also contains the desktop interface. |
| vgmstream-cli | Decoded a generated PCM RIFF and compared rate and samples. The core build has built-in codecs. The extended build also links MPEG, Vorbis, Speex, FFmpeg and two CELT versions. |
| xsv | Selected a named CSV column and counted its data rows. |

The Windows binjgb archive uses the MSYS2 libiconv 1.19.1-1 runtime through SDL3. The matching package source includes the upstream tarball, downstream patches and build recipe. [Runtime source](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-arm64-rc1/mingw-w64-libiconv-1.19.1-1.src.tar.zst) · [SHA-256](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-arm64-rc1/mingw-w64-libiconv-1.19.1-1.src.tar.zst.sha256)

### Build a project

Install Git, Clang, CMake, Ninja, pkg-config and Python 3. Depending on the project, install libpng, libuv, lz4, libdeflate, zlib, libzip, Expat or SDL2. xsv uses Cargo. rFXGen builds raylib 5.5 from a pinned revision. The Windows workflow lists the MSYS2 CLANGARM64 packages. xsv uses the native Rust MSVC target. [Windows build recipe](../.github/workflows/catalog-ports.yml)

Run from the catalog root on ARM64. Use an empty output directory and a native ARM64 Python to check the result.

```sh
git submodule update --init audio/ww2ogg
ports/build.sh audio/ww2ogg build/ww2ogg
python3 ports/check.py ww2ogg build/ww2ogg
```

For binjgb, also fetch `third_party/imgui` in its submodule. For WABT, fetch `third_party/picosha2` and `third_party/wasm-c-api` in its submodule. The extended vgmstream build uses `VGM_CODECS=full`, Make, an ARM64 FFmpeg installation and the native libraries listed above. Both CELT source archives are verified before compilation. For the editor and document converter, follow their individual recipes. [SLADE](slade/) · [Pandoc](pandoc/) · [imgdataopt](../image/imgdataopt/)

The ww2ogg fixture contains a generated 330 Hz tone encoded with libvorbis, wrapped in a Wwise RIFF using the three-header format. Automated checks cover the operations in the table. Interactive editing, real-time audio and compatibility with other game files require separate testing.

## 日本語

配布ファイル名にはプロジェクト、上流のバージョン、対象OSが入っています。展開してから実行してください。一部のツールは `bin/` 以下にあります。各ツールに移植手順とライセンスを含む対応ソースを添付しています。Macでは各アーカイブの `BUILD-INFO.txt` に記載のHomebrewライブラリを導入してください。Windowsの基本版には実行に必要なDLLが付属します。公開後の配布物9件はApple SiliconとWindows ARM64で再ダウンロードし、展開後の機能試験に合格しました。[配布物とハッシュ値](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-arm64-rc1) · [Windowsでのダウンロード後試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46446373201/job/141944787694) · [vgmstream追加コーデック](vgmstream/#日本語)

| ツール | ARM64上の動作試験 |
| --- | --- |
| ww2ogg | 自作のWwise Vorbis音声をOggに変換し、元のVorbisパケット列とSHA-256が一致することを確認。 |
| Guetzli | 自作のグレースケールPNGをJPEGに変換し、フレームの縦横サイズを照合。 |
| maxcso | 自作のディスクイメージをCSOに圧縮・展開し、全バイトを照合。 |
| XLSX I/O | CSVをXLSXに変換してCSVに戻し、全セルの値を照合。 |
| binjgb | 自作のGame Boyプログラムを2フレーム実行し、通常・デバッグ用テストランナーの描画結果を照合。配布物にはエミュレーターとデバッガーも付属。 |
| WABT | WebAssemblyのアセンブル、検証、逆アセンブル、インタープリター実行を行い、関数の戻り値42を確認。 |
| rFXGen | 自作プリセットから22,050 HzのWAVを生成し、音声信号を確認。デスクトップ画面も同じバイナリに含む。 |
| vgmstream-cli | 自作RIFFをデコードし、サンプルレートと全サンプル値を照合。基本版は内蔵コーデックを搭載。拡張構成ではMPEG、Vorbis、Speex、FFmpeg、2世代のCELTもリンク。 |
| xsv | CSVの指定列を抽出し、データ行数を確認。 |

Windows版binjgbのSDL3は、MSYS2のlibiconv 1.19.1-1を利用します。対応ソースには上流tarball、MSYS2のパッチ、ビルド手順を含みます。[ランタイムの対応ソース](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-arm64-rc1/mingw-w64-libiconv-1.19.1-1.src.tar.zst) · [SHA-256](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-arm64-rc1/mingw-w64-libiconv-1.19.1-1.src.tar.zst.sha256)

### ビルド方法

Git、Clang、CMake、Ninja、pkg-config、Python 3を用意します。対象によってlibpng、libuv、lz4、libdeflate、zlib、libzip、Expat、SDL2が必要です。xsvはCargoを使い、rFXGenは固定版のraylib 5.5をソースから取得します。Windowsの依存パッケージはCIに記載しています。xsvはRustのWindows ARM64 MSVCターゲットを使います。[Windows用ビルド設定](../.github/workflows/catalog-ports.yml)

ARM64環境でリポジトリのルートから実行します。出力には空のディレクトリを使い、検証はARM64版のPythonで実行してください。

```sh
git submodule update --init audio/ww2ogg
ports/build.sh audio/ww2ogg build/ww2ogg
python3 ports/check.py ww2ogg build/ww2ogg
```

binjgbではサブモジュール内の `third_party/imgui`、WABTでは `third_party/picosha2` と `third_party/wasm-c-api` も取得します。vgmstreamの拡張構成は `VGM_CODECS=full`、Make、ARM64版FFmpegと上記の音声ライブラリを使います。CELTは2版ともソースのハッシュを照合します。エディターと文書変換ツールは個別の手順を参照してください。[SLADE](slade/) · [Pandoc](pandoc/) · [imgdataopt](../image/imgdataopt/)

ww2oggのテスト音声は330 Hzの自作音をlibvorbisでエンコードし、ヘッダー3個のWwise RIFF形式に格納したものです。自動試験の範囲は上表の操作です。GUI操作、リアルタイム再生、各ゲーム固有のファイルとの互換性は個別の検証が必要です。
