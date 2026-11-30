# Document conversion

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## Pandoc

**Convert Markdown, HTML, DOCX and more** — Windows candidate, Mac arm64 ships.

GPL-2.0-or-later. The official release includes arm64 macOS ZIP and PKG files. The Windows ZIP and MSI are x86-64. A Windows ARM64 build needs a compatible Haskell toolchain. Compare the JSON document tree produced from the same Markdown fixture, then check a DOCX round trip. [Release 3.14](https://github.com/jgm/pandoc/releases/tag/3.14) · [Pinned source](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

文書変換

### Pandoc

**Markdown・HTML・DOCXなどを相互変換** — Windows候補。Macは公式ARM64版あり。

GPL-2.0-or-later。公式のMac用ZIP・PKGにはarm64版があり、Windows用ZIP・MSIはx86-64。Windows ARM64版には対応するHaskellツールチェーンが必要。同じMarkdownから生成したJSON文書ツリーを比較し、DOCXへの変換と再読み込みも確かめる。 [公式リリース 3.14](https://github.com/jgm/pandoc/releases/tag/3.14) · [固定したソース](https://github.com/jgm/pandoc/tree/3dde36a9ddd68b8677397d9c59c891d9b8763b89)
