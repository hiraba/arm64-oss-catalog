# Audio tools

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## ww2ogg

**Convert Wwise Vorbis to Ogg Vorbis** — Mac and Windows candidates.

BSD-3-Clause. The executable in the official ZIP is a Windows x86 PE32 binary. For both targets, convert a licensed Wwise Vorbis sample with its required codebook and compare decoded PCM and sample count. [Release 0.24](https://github.com/hcs64/ww2ogg/releases/tag/0.24) · [Pinned source](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec)

## vgmstream-cli

**Decode game audio to PCM** — Windows CLI candidate, Mac arm64 ships.

The CLI executable in the Mac ZIP is arm64. The two Windows ZIPs contain x86 and x86-64 CLI executables. This entry covers the command-line decoder. The core license is ISC-style, with additional notices for other components. Compare decoded channels, sample rate and PCM on an openly licensed fixture. [Release r2168](https://github.com/vgmstream/vgmstream/releases/tag/r2168) · [Pinned source](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) · [Core license](https://github.com/vgmstream/vgmstream/blob/r2168/COPYING)

## rFXGen

**Synthesize game sound effects** — Windows candidate, Mac Universal ships.

zlib license. The Mac app contains x86-64 and arm64 slices. The Windows executable is x86-64. Render a saved .rfx preset on both platforms and compare WAV channels, sample rate and duration. Also exercise playback in the GUI. [Release 5.0](https://github.com/raysan5/rfxgen/releases/tag/5.0) · [Pinned source](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d)

## Lossless audio

FLAC and WavPack compress and restore PCM audio. Both include metadata tools. [Build and usage guide](../expansion/codecs/) · [Downloads](../expansion/)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

ゲーム音声

### ww2ogg

**Wwise音声をOgg Vorbisに変換** — Mac・Windows候補。

BSD-3-Clause。公式ZIP内の実行ファイルはWindows x86（PE32）。両OSで利用許諾のあるWwise Vorbis素材を必要なコードブックとともに変換し、デコード後のPCMとサンプル数を照合する。 [公式リリース 0.24](https://github.com/hcs64/ww2ogg/releases/tag/0.24) · [固定したソース](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec)

### vgmstream-cli

**ゲーム音声をPCMに変換** — Windows CLI候補。Macは公式ARM64版あり。

Mac版ZIPのCLI本体はarm64、Windows版の2種類のZIPはx86とx86-64。対象はコマンドラインデコーダー。コアの許諾はISC形式で、他の構成要素にも個別の表示がある。利用許諾のある素材をデコードし、チャンネル数・サンプルレート・PCMを照合する。 [公式リリース r2168](https://github.com/vgmstream/vgmstream/releases/tag/r2168) · [固定したソース](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) · [コアのライセンス](https://github.com/vgmstream/vgmstream/blob/r2168/COPYING)

### rFXGen

**ゲーム用効果音を合成** — Windows候補。Macは公式Universal版あり。

zlibライセンス。Macアプリはx86-64・arm64のUniversalバイナリ、Windowsの実行ファイルはx86-64。保存済みの.rfxプリセットからWAVを生成してチャンネル数・サンプルレート・長さを比較し、GUIでの再生も確かめる。 [公式リリース 5.0](https://github.com/raysan5/rfxgen/releases/tag/5.0) · [固定したソース](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d)

### 可逆音声圧縮

FLACとWavPackはPCM音声の可逆圧縮・復元とタグ編集に対応しています。 [ビルドと使い方](../expansion/codecs/#日本語) · [ダウンロード](../expansion/#日本語)
