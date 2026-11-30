# Document conversion

[日本語](#日本語)

## Pandoc 3.14

| Platform | Download | Tested operations |
| --- | --- | --- |
| Apple Silicon | [Official macOS ARM64 ZIP](https://github.com/jgm/pandoc/releases/download/3.14/pandoc-3.14-arm64-macOS.zip) | Export a Japanese document to DOCX, read it back, and change its contents through both a Lua filter and an external Python JSON filter |
| Windows on Arm | [Native Windows ARM64 ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2) | Convert Japanese Markdown to DOCX and back. Apply Lua and external JSON filters, including scripts with Japanese filenames. |
| Windows on Arm | [Catalog WASI AOT release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1) | Convert Markdown to DOCX and back. This edition supports in-process conversion and cannot start external filter programs. |

On Windows, extract the native ZIP and run `.\bin\pandoc.exe notes.md -o notes.docx` from the extracted folder. The archive contains the matching source, build plan and notices. [Native build guide](../ports/pandoc-win-native/)

On an Apple Silicon Mac, extract the official ZIP and run the following command from the catalog root with native Python 3. The test checks the executable architecture, version, document structure, formatting and filter output. The verified ZIP has SHA-256 `58d6593884fec9d4424b641b92503c316d9c36decb2891ff8d73ae74dd3b6304`. [Official release and checksums](https://github.com/jgm/pandoc/releases/tag/3.14)

```sh
python3 ports/pandoc/check-native.py ./pandoc-3.14-arm64/bin/pandoc
```

Pandoc uses the GPL-2.0-or-later license. The official 3.14 Windows ZIP and MSI contain x86-64 executables. [Pinned source](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) · [Windows ARM64 build guide](../ports/pandoc/)

## 日本語

### Pandoc 3.14

| OS | ダウンロード | 検証した操作 |
| --- | --- | --- |
| Apple Silicon | [公式macOS ARM64 ZIP](https://github.com/jgm/pandoc/releases/download/3.14/pandoc-3.14-arm64-macOS.zip) | 日本語文書をDOCXに書き出して再度読み込み、Luaフィルターと外部Python JSONフィルターで内容を変更 |
| Windows on Arm | [ネイティブWindows ARM64 ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-native-3.14-arm64.2) | 日本語のMarkdownをDOCXに変換し、再度読み込み。日本語名のLua・外部JSONフィルターの実行を確認。 |
| Windows on Arm | [カタログのWASI AOT版](https://github.com/hiraba/arm64-oss-catalog/releases/tag/pandoc-wasi-3.14-arm64.1) | MarkdownからDOCXへ変換し、再度Markdownに戻して照合。この版はプロセス内で変換を実行し、外部フィルターの起動には対応していません。 |

Windowsではネイティブ版ZIPを展開し、展開先で `.\bin\pandoc.exe notes.md -o notes.docx` を実行します。ZIPには対応ソース、ビルド計画、ライセンスを同梱しています。[ネイティブ版のビルドガイド](../ports/pandoc-win-native/#日本語)

Apple SiliconのMacで公式ZIPを展開し、カタログのルートから上のコマンドをARM64版Python 3で実行すると、実行ファイルのアーキテクチャとバージョン、文書構造、書式、両フィルターの出力を検証できます。確認済みのZIPのSHA-256は英語欄に記載しています。[公式リリースとチェックサム](https://github.com/jgm/pandoc/releases/tag/3.14)

PandocのライセンスはGPL-2.0-or-laterです。公式3.14のWindows用ZIPとMSIにはx86-64版が収録されています。[固定したソース](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89) · [Windows ARM64ビルドガイド](../ports/pandoc/#日本語)
