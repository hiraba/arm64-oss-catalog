# Eleven ARM64 command-line ports

[日本語](#日本語)

These projects had only x86 or x86-64 executables in the upstream **Windows** downloads examined on December 1, 2026. A number of them already ship for Apple Silicon. Each build guide links the inspected releases, records its source versions and describes the checks that exercise the resulting commands.

Both platforms passed the functional checks after downloading the public archives. Tests ran on an Apple Silicon Mac with macOS 15.7.9 and a clean Windows 11 ARM64 runner. Each platform ships 43 ARM64 executables across the 11 archives. [Release and SHA-256 manifest](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-expansion-arm64-rc1) · [Windows download test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46458564995/job/141988200204)

| Use | Project | What you can do | ARM64 downloads |
| --- | --- | --- | --- |
| File compression | [LZ4](codecs/) | Compress a file or stream and restore the original bytes | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/lz4-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/lz4-windows-arm64.zip) |
| Lossless audio | [FLAC](codecs/) | Encode WAV to FLAC or Ogg FLAC and edit metadata | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/flac-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/flac-windows-arm64.zip) |
| Lossless audio | [WavPack](codecs/) | Compress and restore PCM audio and edit tags | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wavpack-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wavpack-windows-arm64.zip) |
| Image conversion | [WebP](media/) | Encode and decode still images, make animations and inspect WebP files | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/webp-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/webp-windows-arm64.zip) |
| Image optimization | [OptiPNG](media/) | Reduce PNG file size while preserving pixels | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/optipng-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/optipng-windows-arm64.zip) |
| Image optimization | [JPEGoptim](media/) | Optimize JPEG coding and strip selected metadata | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/jpegoptim-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/jpegoptim-windows-arm64.zip) |
| XML processing | [Expat · xmlwf](xml/) | Check XML syntax and produce normalized XML | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/expat-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/expat-windows-arm64.zip) |
| Git | [delta](git-tools/) | Display a highlighted, side-by-side diff | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/delta-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/delta-windows-arm64.zip) |
| Game Boy development | [RGBDS](development/) | Assemble, link and fix a ROM and convert tiles with rgbgfx | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/rgbds-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/rgbds-windows-arm64.zip) |
| Retro game development | [WLA-DX](development/) | Assemble and link code for multiple CPU families | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wla-dx-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wla-dx-windows-arm64.zip) |
| Z80 development | [SjASMPlus](development/) | Assemble Z80 programs, including sources that use Lua | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/sjasmplus-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/sjasmplus-windows-arm64.zip) |

Choose the archive for your tool and operating system. After extraction, see its README for executable paths, example commands, licensing and rebuild instructions. Build from the catalog with `python3 expansion/<group>/build.py <project> <empty-directory>`. To check an extracted package offline, pass its directory and append `--check-only`. For example:

```sh
python3 expansion/media/build.py webp ./out/webp
python3 expansion/media/build.py webp ./out/webp --check-only
```

## 日本語

2026年12月1日に確認した**公式Windows配布物**がx86・x86-64向けだったOSSを収録しています。Apple Siliconでは公式版が既にあるツールも含みます。各ガイドから上流の配布ページ、使用したソースの版、テスト内容を確認できます。

公開アーカイブを再ダウンロードし、macOS 15.7.9のApple Silicon実機と新規のWindows 11 ARM64ランナーで全11件の機能試験に合格しました。各OSの配布物には合計43個のARM64実行ファイルが含まれます。[リリースとSHA-256一覧](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-expansion-arm64-rc1) · [Windowsでの再ダウンロード検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46458564995/job/141988200204)

| 用途 | OSS | できること | ARM64版のダウンロード |
| --- | --- | --- | --- |
| ファイル圧縮 | [LZ4](codecs/#日本語) | ファイルやストリームを高速に圧縮・展開 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/lz4-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/lz4-windows-arm64.zip) |
| 可逆音声圧縮 | [FLAC](codecs/#日本語) | WAVをFLAC・Ogg FLACに変換し、タグを編集 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/flac-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/flac-windows-arm64.zip) |
| 可逆音声圧縮 | [WavPack](codecs/#日本語) | PCM音声を圧縮・復元し、タグを編集 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wavpack-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wavpack-windows-arm64.zip) |
| 画像変換 | [WebP](media/#日本語) | 静止画の圧縮・復元、アニメーション作成、WebPの構造確認 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/webp-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/webp-windows-arm64.zip) |
| 画像最適化 | [OptiPNG](media/#日本語) | 画素を保持してPNGのサイズを削減 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/optipng-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/optipng-windows-arm64.zip) |
| 画像最適化 | [JPEGoptim](media/#日本語) | JPEGの符号化を最適化し、指定したメタデータを除去 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/jpegoptim-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/jpegoptim-windows-arm64.zip) |
| XML処理 | [Expat · xmlwf](xml/#日本語) | XMLの構文を検査し、正規化したXMLを出力 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/expat-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/expat-windows-arm64.zip) |
| Git | [delta](git-tools/#日本語) | 差分を色分けし、左右に並べて表示 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/delta-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/delta-windows-arm64.zip) |
| ゲームボーイ開発 | [RGBDS](development/#日本語) | ROMのアセンブル・リンク・ヘッダー修正とタイル変換 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/rgbds-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/rgbds-windows-arm64.zip) |
| レトロゲーム開発 | [WLA-DX](development/#日本語) | 複数のCPU向けのプログラムをアセンブル・リンク | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wla-dx-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/wla-dx-windows-arm64.zip) |
| Z80開発 | [SjASMPlus](development/#日本語) | Luaを含むZ80アセンブリのソースからコードを生成 | [Mac](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/sjasmplus-macos-arm64.tar.gz) · [Windows](https://github.com/hiraba/arm64-oss-catalog/releases/download/catalog-expansion-arm64-rc1/sjasmplus-windows-arm64.zip) |

使いたいツールとOSに合うアーカイブを展開してください。それぞれのREADMEに実行ファイルの場所、使用例、ライセンス、再ビルド手順があります。リポジトリからは `python3 expansion/<グループ>/build.py <プロジェクト> <空の出力先>` でビルドできます。展開済みの配布物をオフラインで動作確認するには、そのディレクトリを指定して `--check-only` を付けます。

```sh
python3 expansion/media/build.py webp ./out/webp
python3 expansion/media/build.py webp ./out/webp --check-only
```
