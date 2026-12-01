# ARM64 OSS Catalog

[日本語](#日本語)

Open-source tools for Apple Silicon and Windows on Arm, grouped by use. The catalog covers 146 projects. The table below lists the original 12. The linked catalogs cover 11 additional CLI projects, three ROM tools and three groups of ten utilities, and three groups of 30 command-line projects. Each guide identifies the package source and the operations tested.

[Download the nine native ports](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-arm64-rc1) · [Pandoc for Windows ARM64](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2) · [Build and test the ports](ports/) · [11 additional projects by use](expansion/) · [Three ROM tools and downloads](next/) · [Ten Windows ARM64 CLI downloads by use](cli-tools/) · [Ten more developer and terminal tools](developer-tools/) · [Ten file and terminal utilities](file-tools/) · [30 ARM64 utilities by use](go-tools/) · [30 platform and development tools](platform-tools/) · [30 Windows ARM64 workbench tools](workbench-tools/)

| Category | Project | Use | ARM64 status |
| --- | --- | --- | --- |
| [Image optimization](image/) | [imgdataopt](image/imgdataopt/) | Optimize opaque PNG and PNM images | Tested on both ARM64 platforms |
| [Image optimization](image/) | [Guetzli](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) | Encode perceptual JPEGs | Both ARM64 platforms · PNG to JPEG |
| [Game audio](audio/) | [ww2ogg](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec) | Convert Wwise Vorbis to Ogg Vorbis | Both ARM64 platforms · Wwise to Ogg |
| [Game audio](audio/) | [vgmstream-cli](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) | Decode game audio to PCM | Both ARM64 platforms · PCM decode |
| [Game audio](audio/) | [rFXGen](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d) | Synthesize game sound effects | Both ARM64 platforms · Preset to WAV |
| [Disc compression](compression/) | [maxcso](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe) | Compress ISO images to CSO | Both ARM64 platforms · ISO/CSO round trip |
| [Game development](game-development/) | [SLADE](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) | Edit Doom maps and game resources | Mac and Windows ARM64 · [Windows build](https://github.com/hiraba/arm64-oss-catalog/releases/tag/slade-3.3.2-arm64.1) · [WAD checks](ports/slade/) |
| [Game development](game-development/) | [binjgb](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde) | Emulate and test Game Boy programs | Both ARM64 platforms · Two-frame ROM execution |
| [Tabular data](data/) | [xsv](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) | Select, join and summarize CSV data | Both ARM64 platforms · CSV select and count |
| [Tabular data](data/) | [XLSX I/O](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) | Read and write spreadsheet values | Both ARM64 platforms · CSV/XLSX round trip |
| [Document conversion](documents/) | [Pandoc](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) | Convert Markdown, HTML, DOCX and more | [Native macOS and Windows · DOCX and filters](documents/) |
| [Developer tools](development/) | [WABT](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48) | Assemble and inspect WebAssembly | Both ARM64 platforms · WAT assembly and execution |

The category pages record the upstream binaries inspected on November 30, 2026. The catalog builds use the pinned sources in the project links.

## Use imgdataopt

Extract the archive and run `./imgdataopt example.ppm example.png` on macOS or `.\imgdataopt.exe example.ppm example.png` in PowerShell on Windows. Both archives include a sample, corresponding source and licenses. [Download the tested archives](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1) · [Usage](image/imgdataopt/) · [Test run](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46434330342)

## Get the sources

```sh
git clone https://github.com/hiraba/arm64-oss-catalog.git
cd arm64-oss-catalog
```

A normal clone includes imgdataopt. To fetch one project, run `git submodule update --init audio/ww2ogg`. To fetch all 11 top-level upstream sources, run `git submodule update --init`. Each upstream project documents its build dependencies.

## License

The catalog index and category notes use the MIT license. Each project retains its upstream license. imgdataopt is GPL-2.0-or-later. [Catalog license](LICENSE) · [imgdataopt notices](image/imgdataopt/NOTICE.md)

## 日本語

Apple SiliconとWindows on Arm向けのOSSを用途別に整理しています。掲載は計146件です。下表に当初の12件を掲載し、追加のCLI 11件、ROM用ツール3件、各10件のツール集3組、各30件のツール集3組を以下から参照できます。各ガイドに配布元と検証した操作を記載しています。

[9件のネイティブ版をダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/catalog-arm64-rc1) · [Windows ARM64用Pandoc](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2) · [ビルドと動作試験](ports/#日本語) · [追加11件を用途別に見る](expansion/#日本語) · [ROM用ツール3件の配布と検証](next/#日本語) · [Windows ARM64版CLI 10件を用途別に見る](cli-tools/#日本語) · [追加の開発・端末ツール10件](developer-tools/#日本語) · [追加のファイル・端末ツール10件](file-tools/#日本語) · [ARM64ツール30件を用途別に見る](go-tools/#日本語) · [開発・運用ツール30件](platform-tools/#日本語) · [Windows ARM64向けの追加30件](workbench-tools/#日本語)

| 用途 | OSS | できること | ARM64の対応状況 |
| --- | --- | --- | --- |
| [画像最適化](image/) | [imgdataopt](image/imgdataopt/) | 不透明なPNG・PNMを最適化 | 両OSのARM64で検証済み |
| [画像最適化](image/) | [Guetzli](https://github.com/google/guetzli/tree/a0f47a297f802630f937a3091964838eaf3b87d8) | 画質を考慮してJPEGを圧縮 | 両OSでPNG → JPEGを確認 |
| [ゲーム音声](audio/) | [ww2ogg](https://github.com/hcs64/ww2ogg/tree/4b4ca8ec4079a42488aae6344c3c52165e210eec) | Wwise音声をOgg Vorbisに変換 | 両OSでWwise → Oggを確認 |
| [ゲーム音声](audio/) | [vgmstream-cli](https://github.com/vgmstream/vgmstream/tree/d9875b1fff307e4759dfb85e49e3d5e6fb196f7c) | ゲーム音声をPCMに変換 | 両OSでPCMデコードを確認 |
| [ゲーム音声](audio/) | [rFXGen](https://github.com/raysan5/rfxgen/tree/6e939f05e22206711c06fc9c069d3d3a0c444d7d) | ゲーム用効果音を合成 | 両OSでプリセット → WAVを確認 |
| [ディスク圧縮](compression/) | [maxcso](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe) | ISOをCSOに圧縮 | 両OSでISOとCSOの往復を確認 |
| [ゲーム開発](game-development/) | [SLADE](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) | Doomのマップや素材を編集 | Mac・Windows ARM64対応 · [Windows版](https://github.com/hiraba/arm64-oss-catalog/releases/tag/slade-3.3.2-arm64.1) · [WADの動作試験](ports/slade/#日本語) |
| [ゲーム開発](game-development/) | [binjgb](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde) | Game Boyプログラムを実行・検証 | 両OSでROMの2フレーム実行を確認 |
| [表データ処理](data/) | [xsv](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) | CSVの列選択・結合・集計 | 両OSでCSV列選択・行数集計を確認 |
| [表データ処理](data/) | [XLSX I/O](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) | XLSXのセル値を読み書き | 両OSでCSVとXLSXの往復を確認 |
| [文書変換](documents/) | [Pandoc](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) | Markdown・HTML・DOCXなどを相互変換 | [両OSでネイティブ動作・DOCX・フィルターを確認](documents/#日本語) |
| [開発ツール](development/) | [WABT](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48) | WebAssemblyをアセンブル・確認 | 両OSでWATの変換・実行を確認 |

各カテゴリには2026年11月30日に調査した上流版の配布状況も掲載しています。このカタログのビルドは、リンク先の固定コミットを使用しています。

### imgdataoptを使う

配布ZIPを展開し、Macでは `./imgdataopt example.ppm example.png`、WindowsのPowerShellでは `.\imgdataopt.exe example.ppm example.png` を実行します。ZIPにはサンプル画像、対応するソース、ライセンスが付属します。[検証済みZIPをダウンロード](https://github.com/hiraba/arm64-oss-catalog/releases/tag/imgdataopt-v0.1.0-rc.1) · [日本語の使い方](image/imgdataopt/ARM64.md) · [両OSのテスト履歴](https://github.com/hiraba/arm64-oss-catalog/actions/workflows/arm64.yml)

### ソースを取得する

```sh
git clone https://github.com/hiraba/arm64-oss-catalog.git
cd arm64-oss-catalog
```

imgdataoptのソースは通常のcloneに含まれます。各ツールは用途別のGitサブモジュールです。たとえば音声変換ツールだけを取得するには次のコマンドを使います。

```sh
git submodule update --init audio/ww2ogg
```

11件すべてのトップレベルのソースを取得するには `git submodule update --init` を使います。各ツールのビルド依存関係は上流の手順を参照してください。

### ライセンス

カタログの索引とカテゴリ解説はMITライセンスです。各ツールには元のライセンスが適用されます。imgdataopt本体はGPL-2.0-or-laterです。[カタログのライセンス](LICENSE) · [imgdataoptの著作権表示と依存ライブラリ](image/imgdataopt/NOTICE.md)
