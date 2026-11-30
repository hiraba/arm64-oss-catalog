# Image optimization

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## imgdataopt

**Optimize opaque PNG and PNM images** — Tested on both ARM64 platforms.

The upstream pdfsizeopt packages include an x86-64 Mac binary and an x86 Windows binary. This GPL-2.0-or-later port passed a 40-image comparison with the Intel encoder on both ARM64 platforms. Palette transparency and metadata are discarded. [Port and build instructions](imgdataopt/) · [Upstream binaries](https://github.com/pts/pdfsizeopt/blob/master/latest_libexec.txt) · [Test run](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46434330342)

## Guetzli

**Encode perceptual JPEGs** — Windows candidate, Mac on Homebrew.

Apache-2.0. The release ships x86-64 for Mac and x86/x86-64 for Windows. Homebrew lists Apple Silicon bottles. A Windows ARM64 port can be checked by encoding a test image and decoding the resulting JPEG with a separate decoder. [Release v1.0.1](https://github.com/google/guetzli/releases/tag/v1.0.1) · [Pinned source](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) · [Homebrew bottles](https://formulae.brew.sh/formula/guetzli)

## More image tools

WebP includes encoders, decoders and animation tools. OptiPNG and JPEGoptim optimize PNG and JPEG files. [Build and usage guide](../expansion/media/) · [Downloads](../expansion/)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

画像最適化

### imgdataopt

**不透明なPNG・PNMを最適化** — 両OSのARM64で検証済み。

元のpdfsizeopt配布物にはMac x86-64版とWindows x86版が同梱されている。このGPL-2.0-or-laterの移植版は、両OSのARM64で40枚のPNG出力がIntel版と一致した。パレットの透明度やメタデータは失われる。 [移植ソースと手順](imgdataopt/) · [作者の配布一覧](https://github.com/pts/pdfsizeopt/blob/master/latest_libexec.txt) · [実行テスト](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46434330342)

### Guetzli

**画質を考慮してJPEGを圧縮** — Windows候補。MacはHomebrew版あり。

Apache-2.0。公式配布はMac x86-64、Windows x86・x86-64。HomebrewにはApple Silicon版がある。Windows ARM64版は、画像をJPEGに変換し、別のデコーダーで読み込んで検証できる。 [公式リリース v1.0.1](https://github.com/google/guetzli/releases/tag/v1.0.1) · [固定したソース](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) · [Homebrewの配布状況](https://formulae.brew.sh/formula/guetzli)

### 画像変換・最適化ツール

WebPの符号化・復号・アニメーション作成、OptiPNGによるPNG最適化、JPEGoptimによるJPEG最適化を収録しています。 [ビルドと使い方](../expansion/media/#日本語) · [ダウンロード](../expansion/#日本語)
