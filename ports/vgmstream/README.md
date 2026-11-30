# vgmstream-cli r2168 with external codecs

[日本語](#日本語)

The core archive is self-contained on Windows. The additional `vgmstream-r2168-codecs-windows-arm64.zip` uses ARM64 libraries from MSYS2 for FFmpeg, mpg123, Vorbis and Speex, and statically includes CELT 0.6.1 and 0.11.0. In an MSYS2 CLANGARM64 terminal, install the dependencies, then run the executable from the extracted directory.

```sh
pacman -S --needed mingw-w64-clang-aarch64-ffmpeg mingw-w64-clang-aarch64-mpg123 mingw-w64-clang-aarch64-libvorbis mingw-w64-clang-aarch64-speex
./vgmstream-cli.exe -o decoded.wav input.wem
```

The tested FFmpeg DLLs use avcodec 63, avformat 63 and avutil 61. A future FFmpeg major upgrade requires rebuilding the CLI. On Apple Silicon, install the codec libraries with `brew install ffmpeg mpg123 libvorbis speex` and set `VGM_CODECS=full` when running the catalog build. Both native builds decoded the generated Wwise Vorbis tone to 2,646 samples at 22,050 Hz. The functional test covers one Vorbis file and the PCM fixture. [Windows run](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46442212891) · [Upstream Mac release](https://github.com/vgmstream/vgmstream/releases/tag/r2168)

## 日本語

Windowsの基本版は付属ファイルで実行できます。追加の `vgmstream-r2168-codecs-windows-arm64.zip` はFFmpeg、mpg123、Vorbis、SpeexにMSYS2のARM64版を使い、CELT 0.6.1と0.11.0を静的に組み込んでいます。MSYS2のCLANGARM64ターミナルで依存パッケージを導入し、展開先から実行してください。

```sh
pacman -S --needed mingw-w64-clang-aarch64-ffmpeg mingw-w64-clang-aarch64-mpg123 mingw-w64-clang-aarch64-libvorbis mingw-w64-clang-aarch64-speex
./vgmstream-cli.exe -o decoded.wav input.wem
```

検証したFFmpeg DLLのABIはavcodec 63、avformat 63、avutil 61です。メジャーバージョンが変わった場合はCLIを再ビルドしてください。Apple Siliconでは `brew install ffmpeg mpg123 libvorbis speex` で依存関係を導入し、カタログのビルド時に `VGM_CODECS=full` を指定します。両OSとも、自作のWwise Vorbis音声を22,050 Hz・2,646サンプルにデコードできました。検証に使ったのはこの音声とPCM素材です。[Windows実機試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46442212891) · [Mac用公式配布](https://github.com/vgmstream/vgmstream/releases/tag/r2168)
