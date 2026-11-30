# Tabular data

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## xsv

**Select, join and summarize CSV data** — Windows candidate, historical Mac ARM64 bottles.

MIT or Unlicense. Upstream is archived. Its release lists x86-64 Mac and x86/x86-64 Windows binaries. Homebrew lists Apple Silicon bottles but marks its formula disabled. For a compatibility port, compare selection and join results on quoted CSV fields. [Release 0.13.0](https://github.com/BurntSushi/xsv/releases/tag/0.13.0) · [Pinned source](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) · [Homebrew status](https://formulae.brew.sh/formula/xsv)

## XLSX I/O

**Read and write spreadsheet values** — Windows candidate, Mac on Homebrew.

MIT license. Both conversion tools in the upstream win32 and win64 ZIPs are x86 and x86-64 respectively. Homebrew ships Apple Silicon bottles. For Windows ARM64, round-trip a table through CSV and XLSX and compare cell values, including Unicode text. [Release 0.2.37](https://github.com/brechtsanders/xlsxio/releases/tag/0.2.37) · [Pinned source](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) · [Homebrew bottles](https://formulae.brew.sh/formula/xlsxio)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

表データ処理

### xsv

**CSVの列選択・結合・集計** — Windows候補。Mac ARM64の配布実績あり。

MITまたはUnlicense。上流はアーカイブ済み。公式配布はMac x86-64、Windows x86・x86-64。HomebrewにはApple Silicon版の配布記録があるが、formulaは無効化されている。既存環境との互換性を目的に、引用符を含むCSVで列選択・結合の結果を比較できる。 [公式リリース 0.13.0](https://github.com/BurntSushi/xsv/releases/tag/0.13.0) · [固定したソース](https://github.com/BurntSushi/xsv/tree/2b4cbaa0eecf7b507a612632fe00289b1b358c15) · [Homebrewの状態](https://formulae.brew.sh/formula/xsv)

### XLSX I/O

**XLSXのセル値を読み書き** — Windows候補。MacはHomebrew版あり。

MITライセンス。公式win32・win64の両ZIP内で、2本の変換CLIはそれぞれx86・x86-64。HomebrewにはApple Silicon版がある。Windows ARM64では日本語を含む表をCSVとXLSXの間で往復させ、セル値を照合する。 [公式リリース 0.2.37](https://github.com/brechtsanders/xlsxio/releases/tag/0.2.37) · [固定したソース](https://github.com/brechtsanders/xlsxio/tree/a8b74053127033fcd4788c1a3e651e47c79aa21d) · [Homebrewの配布状況](https://formulae.brew.sh/formula/xlsxio)
