# ARM64 OSS Catalog

[日本語](#日本語)

Open-source tools for Apple Silicon and Windows on Arm, grouped by use. Of the 12 projects below, imgdataopt has a tested port distributed here. The other 11 link to pinned upstream sources. Each category records the release inspected, its architecture and a suggested compatibility check.

| Category | Project | Use | ARM64 status |
| --- | --- | --- | --- |
| [Image optimization](image/) | [imgdataopt](image/imgdataopt/) | Optimize opaque PNG and PNM images | Tested on both ARM64 platforms |
| [Image optimization](image/) | [Guetzli](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) | Encode perceptual JPEGs | Windows candidate, Mac on Homebrew |
| [Game audio](audio/) | [ww2ogg](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec) | Convert Wwise Vorbis to Ogg Vorbis | Mac and Windows candidates |
| [Game audio](audio/) | [vgmstream-cli](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) | Decode game audio to PCM | Windows CLI candidate, Mac arm64 ships |
| [Game audio](audio/) | [rFXGen](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d) | Synthesize game sound effects | Windows candidate, Mac Universal ships |
| [Disc compression](compression/) | [maxcso](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe) | Compress ISO images to CSO | Mac and Windows candidates |
| [Game development](game-development/) | [SLADE](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) | Edit Doom maps and game resources | Windows candidate, Mac arm64 ships |
| [Game development](game-development/) | [binjgb](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde) | Emulate and test Game Boy programs | Mac and Windows candidates |
| [Tabular data](data/) | [xsv](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) | Select, join and summarize CSV data | Windows candidate, historical Mac ARM64 bottles |
| [Tabular data](data/) | [XLSX I/O](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) | Read and write spreadsheet values | Windows candidate, Mac on Homebrew |
| [Document conversion](documents/) | [Pandoc](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) | Convert Markdown, HTML, DOCX and more | Windows candidate, Mac arm64 ships |
| [Developer tools](development/) | [WABT](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48) | Assemble and inspect WebAssembly | Windows candidate, Mac arm64 ships |

Release assets checked on November 30, 2026. Candidate status describes native distribution in the cited release. Known third-party packages are identified separately.

## Use imgdataopt

Extract the archive and run `./imgdataopt example.ppm example.png` on macOS or `.\imgdataopt.exe example.ppm example.png` in PowerShell on Windows. Both archives include a sample, corresponding source and licenses. [Download the tested archives](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1) · [Usage](image/imgdataopt/) · [Test run](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46434330342)

## Get the sources

```sh
git clone https://github.com/hiraba/arm64-oss-catalog.git
cd arm64-oss-catalog
```

A normal clone includes imgdataopt. To fetch one candidate, run `git submodule update --init audio/ww2ogg`. To fetch all 11 top-level candidate sources, run `git submodule update --init`. Each upstream project documents its build dependencies.

## License

The catalog index and category notes use the MIT license. Each project retains its upstream license. imgdataopt is GPL-2.0-or-later. [Catalog license](LICENSE) · [imgdataopt notices](image/imgdataopt/NOTICE.md)

## 日本語

Apple SiliconとWindows on Arm向けのOSSを用途別に整理しています。全12件のうち、imgdataoptはこのリポジトリで検証・配布する移植版です。ほかの11件は作者のリリース時点にソースを固定した候補です。各カテゴリに調査した版、配布CPU、移植後に確かめる項目を記載しています。

| 用途 | OSS | できること | ARM64の対応状況 |
| --- | --- | --- | --- |
| [画像最適化](image/) | [imgdataopt](image/imgdataopt/) | 不透明なPNG・PNMを最適化 | 両OSのARM64で検証済み |
| [画像最適化](image/) | [Guetzli](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) | 画質を考慮してJPEGを圧縮 | Windows候補。MacはHomebrew版あり |
| [ゲーム音声](audio/) | [ww2ogg](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec) | Wwise音声をOgg Vorbisに変換 | Mac・Windows候補 |
| [ゲーム音声](audio/) | [vgmstream-cli](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) | ゲーム音声をPCMに変換 | Windows CLI候補。Macは公式ARM64版あり |
| [ゲーム音声](audio/) | [rFXGen](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d) | ゲーム用効果音を合成 | Windows候補。Macは公式Universal版あり |
| [ディスク圧縮](compression/) | [maxcso](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe) | ISOをCSOに圧縮 | Mac・Windows候補 |
| [ゲーム開発](game-development/) | [SLADE](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) | Doomのマップや素材を編集 | Windows候補。Macは公式ARM64版あり |
| [ゲーム開発](game-development/) | [binjgb](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde) | Game Boyプログラムを実行・検証 | Mac・Windows候補 |
| [表データ処理](data/) | [xsv](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) | CSVの列選択・結合・集計 | Windows候補。Mac ARM64の配布実績あり |
| [表データ処理](data/) | [XLSX I/O](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) | XLSXのセル値を読み書き | Windows候補。MacはHomebrew版あり |
| [文書変換](documents/) | [Pandoc](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) | Markdown・HTML・DOCXなどを相互変換 | Windows候補。Macは公式ARM64版あり |
| [開発ツール](development/) | [WABT](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48) | WebAssemblyをアセンブル・確認 | Windows候補。Macは公式ARM64版あり |

配布状況の確認日は2026年11月30日です。「候補」は記載したリリースでのネイティブ配布状況に基づきます。第三者による配布は確認できたものを併記しています。

### imgdataoptを使う

配布ZIPを展開し、Macでは `./imgdataopt example.ppm example.png`、WindowsのPowerShellでは `.\imgdataopt.exe example.ppm example.png` を実行します。ZIPにはサンプル画像、対応するソース、ライセンスが付属します。[検証済みZIPをダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1) · [日本語の使い方](image/imgdataopt/ARM64.md) · [両OSのテスト履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/arm64.yml)

### ソースを取得する

```sh
git clone https://github.com/hiraba/arm64-oss-catalog.git
cd arm64-oss-catalog
```

imgdataoptのソースは通常のcloneに含まれます。候補ツールは用途別のGitサブモジュールです。たとえば音声変換ツールだけを取得するには次のコマンドを使います。

```sh
git submodule update --init audio/ww2ogg
```

11件すべてのトップレベルのソースを取得するには `git submodule update --init` を使います。各ツールのビルド依存関係は上流の手順を参照してください。

### ライセンス

カタログの索引とカテゴリ解説はMITライセンスです。各ツールには元のライセンスが適用されます。imgdataopt本体はGPL-2.0-or-laterです。[カタログのライセンス](LICENSE) · [imgdataoptの著作権表示と依存ライブラリ](image/imgdataopt/NOTICE.md)
