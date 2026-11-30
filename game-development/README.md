# Game development

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## SLADE

**Edit Doom maps and game resources** — Windows candidate, Mac arm64 ships.

The repository includes the GNU GPL v2 license text. Upstream offers arm64 and x64 DMGs for Mac and an x64 archive and installer for Windows. Test a Windows ARM64 build by opening, editing, saving and reopening a test map. [Release 3.3.2](https://github.com/sirjuddington/SLADE/releases/tag/3.3.2) · [Pinned source](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) · [License](https://github.com/sirjuddington/SLADE/blob/3.3.2/LICENSE)

## binjgb

**Emulate and test Game Boy programs** — Mac and Windows candidates.

MIT license. In the official archives the desktop emulator, debugger and test runners are x86-64 Mach-O on Mac and x86-64 PE on Windows. Run the same freely distributable test ROM with the headless tester on each ARM64 build and compare frame output at a fixed frame count. [Release v0.1.11](https://github.com/binji/binjgb/releases/tag/v0.1.11) · [Pinned source](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde)

## Retro assemblers

RGBDS builds Game Boy ROMs and graphics. WLA-DX targets multiple CPU families. SjASMPlus supports Z80 assembly and Lua scripting. [Build and usage guide](../expansion/development/) · [Downloads](../expansion/)

## ROM patching, assembly and graphics

Create and apply IPS or BPS patches with Floating IPS, assemble 65C816 code with Asar, or convert PNG graphics to console tiles, maps and palettes with SuperFamiconv. [Native downloads and tests](../next/)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

ゲーム開発

### SLADE

**Doomのマップや素材を編集** — Windows候補。Macは公式ARM64版あり。

公式リポジトリにGNU GPL v2の本文が付属する。Macはarm64・x64用DMG、Windowsはx64用アーカイブとインストーラーが配布されている。Windows ARM64版では、テストマップを開いて編集・保存し、再度読み込めることを確かめる。 [公式リリース 3.3.2](https://github.com/sirjuddington/SLADE/releases/tag/3.3.2) · [固定したソース](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf) · [ライセンス](https://github.com/sirjuddington/SLADE/blob/3.3.2/LICENSE)

### binjgb

**Game Boyプログラムを実行・検証** — Mac・Windows候補。

MITライセンス。公式アーカイブ内のエミュレーター、デバッガー、テストランナーはいずれもMacがx86-64 Mach-O、Windowsがx86-64 PE。再配布可能な同じテストROMを各ARM64版で一定フレーム数だけ実行し、フレーム出力を比較する。 [公式リリース v0.1.11](https://github.com/binji/binjgb/releases/tag/v0.1.11) · [固定したソース](https://github.com/binji/binjgb/tree/8abd0d38d5bf109d7c280b27d815a8b53168adde)

### レトロゲーム用アセンブラ

RGBDSはゲームボーイのROMとタイル画像、WLA-DXは複数のCPU、SjASMPlusはLuaを組み込んだZ80アセンブリに対応しています。 [ビルドと使い方](../expansion/development/#日本語) · [ダウンロード](../expansion/#日本語)

### ROMパッチ・アセンブル・画像変換

Floating IPSはIPS・BPS差分を作成・適用し、Asarは65C816コードをアセンブルします。SuperFamiconvはPNGからゲーム機用のタイル・マップ・パレットを生成します。[ARM64版の配布と試験](../next/#日本語)
