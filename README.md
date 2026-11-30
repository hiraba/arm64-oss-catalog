# ARM64 OSS Catalog

Apple SiliconとWindows on Armで使うためのOSSカタログ。画像・音声・圧縮・ゲーム制作から目的に合うツールを探せます。imgdataoptは、このリポジトリでビルドとテストを行う移植版です。他の4件は移植候補として、作者が配布した版のソースを固定しています。

| 用途 | OSS | できること | ARM64の対応状況 |
| --- | --- | --- | --- |
| [画像](image/) | [imgdataopt](image/imgdataopt/) | 不透明なPNG・PNMの色数やビット深度を最適化 | Mac・Windows ARM64で実行検証済み。両OSとも公式Intel版と40画像で一致 |
| [画像](image/) | [Guetzli](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) | 画質を考慮してJPEGを圧縮 | Apple Silicon版はHomebrewにあり。Windows ARM64は移植候補 |
| [音声](audio/) | [ww2ogg](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec) | WwiseのVorbis音声を標準Ogg Vorbisへ変換 | 公式ZIPにはWindows x86版。両OSのARM64ビルドが候補 |
| [圧縮](compression/) | [maxcso](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe) | ISOディスクイメージをCSOに圧縮 | 公式配布はWindows x86・x64。両OSのARM64ビルドが候補 |
| [ゲーム制作](game-development/) | [SLADE](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) | Doom向けのマップやゲーム素材を編集 | Apple Siliconは作者が配布。Windows ARM64が移植候補 |

配布状況は2026年11月30日に各カテゴリに記載したリリースで確認しました。「候補」はこのカタログでARM64版を配布していないツールです。サードパーティー製ビルドの有無は、確認できたものだけを記載しています。

## imgdataoptを使う

配布ZIPを展開し、Macでは `./imgdataopt example.ppm example.png`、WindowsのPowerShellでは `.\imgdataopt.exe example.ppm example.png` を実行します。ZIPにはサンプル画像、対応するソース、ライセンスが付属します。[検証済みZIPをダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1) · [日本語の使い方](image/imgdataopt/ARM64.md) · [両OSのテスト履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/arm64.yml)

## ソースを取得する

```sh
git clone https://github.com/hiraba/arm64-oss-catalog.git
cd arm64-oss-catalog
```

imgdataoptのソースは通常のcloneに含まれます。候補ツールは用途別のGitサブモジュールです。たとえば音声変換ツールだけを取得するには次のコマンドを使います。

```sh
git submodule update --init audio/ww2ogg
```

4件すべてのトップレベルのソースを取得するには `git submodule update --init` を使います。各ツールのビルド依存関係は上流の手順を参照してください。

## ライセンス

カタログの索引とカテゴリ解説はMITライセンスです。各ツールには元のライセンスが適用されます。imgdataopt本体はGPL-2.0-or-laterです。[カタログのライセンス](LICENSE) · [imgdataoptの著作権表示と依存ライブラリ](image/imgdataopt/NOTICE.md)
