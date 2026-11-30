# 画像の最適化

## imgdataopt

不透明なPNGやバイナリPNMを変換するCLI。作者のpdfsizeoptに同梱されたMac版はx86_64、Windows版はx86だった。このカタログにはGPL-2.0-or-laterのソースと、Mac・Windows ARM64向けビルドを収録している。アルファチャンネルやメタデータを保持したい画像には適さない。[ソースと手順](imgdataopt/) · [作者の配布一覧](https://github.com/pts/pdfsizeopt/blob/master/latest_libexec.txt)

## Guetzli

視覚特性を考慮するJPEGエンコーダー。Apache-2.0。公式v1.0.1のリリースにはIntel Mac x86-64とWindows x86・x86-64用のバイナリがある。HomebrewはApple Silicon用のパッケージを提供している。移植候補はWindows ARM64版で、確認対象はJPEGの生成と既存デコーダーでの読み込み。[公式リリース](https://github.com/google/guetzli/releases/tag/v1.0.1) · [Homebrewの配布状況](https://formulae.brew.sh/formula/guetzli)
