# 音声変換

## ww2ogg

WwiseのRIFF/RIFXコンテナ内のVorbis音声を、一般的なプレーヤーで読めるOgg Vorbisに変換するCLI。BSD-3-Clause。公式0.24のZIP内の実行ファイルはWindows x86（PE32）だった。このカタログにはその版のソースを固定している。[公式リリース](https://github.com/hcs64/ww2ogg/releases/tag/0.24) · [ソースと対応形式](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec)

Apple SiliconとWindows ARM64が移植候補。検証には利用許諾のあるWwise Vorbis素材を使い、必要なコードブックを指定して変換し、デコーダーで出力のサンプル数とPCMを照合する。
