# ROM patching, assembly and graphics tools

[日本語](#日本語)

Download a native build for your operating system. The archives include the matching source, license notices and offline rebuild instructions. [Release and SHA-256 checksums](https://github.com/hiraba/arm64-oss-catalog/releases/tag/rom-tools-arm64-rc1)

| Tool and usage | Apple Silicon | Windows ARM64 |
| --- | --- | --- |
| [Floating IPS v198](flips/README.md) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/flips-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/flips-windows-arm64.zip) |
| [Asar 1.91](asar-sfc/asar.md) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/asar-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/asar-windows-arm64.zip) |
| [SuperFamiconv 0.12.0-beta4](asar-sfc/superfamiconv.md) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/superfamiconv-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/superfamiconv-windows-arm64.zip) |

## What was tested

- **Floating IPS** creates and applies IPS and BPS patches with the CLI on both platforms. On Windows, the native GUI opens and saves paths containing Japanese characters and spaces. The BPS test reopens the intermediate file saved by the IPS test and checks the final bytes. [Windows GUI test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46462135431)
- **Asar** passes all 94 upstream assembler tests through the CLI and all 94 through the shared library on each platform. The package test assembles a 32 KiB ROM through each interface and compares every byte.
- **SuperFamiconv** passes 90 upstream tests on each platform. With mirrored tile reuse enabled and disabled, the map, tile and palette bytes match the upstream macOS Universal binary. [Windows Asar and SuperFamiconv tests](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46461933035)

To repeat the package checks on an ARM64 host, install native Python 3 and the GitHub CLI. From the catalog root, use a fresh output directory. On Windows, use PowerShell 7 for the GUI test.

```sh
python3 next/distribute.py download all ./rom-tools-download --tag rom-tools-arm64-rc1
```

The published archives were downloaded again and tested on an Apple Silicon Mac and a Windows 11 ARM64 runner. [Windows release verification](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46464674839/job/142010000453)

## Upstream distributions

The executable in each Windows archive listed below had PE machine type `0x8664` (x86-64) when inspected on November 30, 2026.

| Use | Project and pinned source | macOS distribution | Windows distribution | License |
| --- | --- | --- | --- | --- |
| Create and apply binary differences | [Floating IPS v198](https://github.com/Sir-Walrus/Flips/tree/359d414cff73b3e0400871d3c288a59b36564834) | The release lists Linux and Windows assets | `flips-windows.zip` contains an x86-64 GUI with CLI support | [GPL-3.0-or-later](https://github.com/Sir-Walrus/Flips/blob/359d414cff73b3e0400871d3c288a59b36564834/COPYING) · [Release](https://github.com/Sir-Walrus/Flips/releases/tag/v198) |
| Assemble SNES programs | [Asar v1.91](https://github.com/RPGHacker/asar/tree/6a6dbdaed8cb773e583052ce4f66375bd896c3a1) | Apple Silicon bottles available via [Homebrew](https://formulae.brew.sh/formula/asar) | `asar191.zip` contains an x86-64 CLI | [LGPL-3.0-or-later; separate DLL interface license](https://github.com/RPGHacker/asar/blob/6a6dbdaed8cb773e583052ce4f66375bd896c3a1/LICENSE) · [Release](https://github.com/RPGHacker/asar/releases/tag/v1.91) |
| Convert PNGs to console tile graphics | [SuperFamiconv v0.12.0-beta4](https://github.com/Optiroc/SuperFamiconv/tree/ee30a652c4ec46cb3898f93535e02cf4e6b817c5) | Official Universal binary contains arm64 and x86_64 | The official win64 ZIP contains an x86-64 CLI | [MIT](https://github.com/Optiroc/SuperFamiconv/blob/ee30a652c4ec46cb3898f93535e02cf4e6b817c5/LICENSE) · [Release](https://github.com/Optiroc/SuperFamiconv/releases/tag/v0.12.0-beta4) |

## 日本語

各ツールのARM64ネイティブ版をダウンロードできます。配布物には対応するソース、ライセンス、オフラインでの再ビルド手順を同梱しています。[リリースとSHA-256チェックサム](https://github.com/hiraba/arm64-oss-catalog/releases/tag/rom-tools-arm64-rc1)

| ツールと使い方 | Apple Silicon | Windows ARM64 |
| --- | --- | --- |
| [Floating IPS v198](flips/README.md#日本語) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/flips-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/flips-windows-arm64.zip) |
| [Asar 1.91](asar-sfc/asar.md#日本語) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/asar-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/asar-windows-arm64.zip) |
| [SuperFamiconv 0.12.0-beta4](asar-sfc/superfamiconv.md#日本語) | [tar.gz](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/superfamiconv-macos-arm64.tar.gz) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/rom-tools-arm64-rc1/superfamiconv-windows-arm64.zip) |

### 検証した操作

- **Floating IPS** は両OSのCLIでIPS・BPS差分を生成・適用しました。WindowsのGUIでも日本語と空白を含むファイル名で開く・保存する操作を確認しました。IPSで保存した中間ファイルをBPSの入力として再度開き、出力の全バイトが一致しました。[Windows GUI試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46462135431)
- **Asar** は両OSともCLIと共有ライブラリそれぞれで上流の94テストに合格しました。配布物の試験では両方のインターフェースで32 KiBのROMを生成し、全バイトを照合します。
- **SuperFamiconv** は両OSで上流の90テストに合格しました。タイルの反転再利用を切り替えた両条件で、マップ・タイル・パレットの全バイトが公式macOS Universal版の出力と一致しました。[WindowsでのAsar・SuperFamiconvの試験](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46461933035)

配布物の試験を再現するには、ARM64版Python 3とGitHub CLIを用意し、上のコマンドをカタログのルートから実行してください。ダウンロード先には新しいフォルダーを指定します。WindowsではGUI試験用にPowerShell 7も必要です。

公開後に各アーカイブを取得し直し、Apple Silicon実機とWindows 11 ARM64ランナーで動作を再確認しました。[Windowsでの公開物の検証](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46464674839/job/142010000453)

### 上流の配布状況

2026年11月30日に下表のWindows用ZIPを展開し、各実行ファイルのPEヘッダーでCPU型 `0x8664`（x86-64）を確認しました。

| 用途 | プロジェクト・固定ソース | macOSの配布状況 | Windowsの配布状況 | ライセンス |
| --- | --- | --- | --- | --- |
| バイナリ差分の生成・適用 | [Floating IPS v198](https://github.com/Sir-Walrus/Flips/tree/359d414cff73b3e0400871d3c288a59b36564834) | 該当リリースの配布先はLinuxとWindows | `flips-windows.zip` のGUI・CLI兼用バイナリはx86-64 | [GPL-3.0-or-later](https://github.com/Sir-Walrus/Flips/blob/359d414cff73b3e0400871d3c288a59b36564834/COPYING) · [公式リリース](https://github.com/Sir-Walrus/Flips/releases/tag/v198) |
| SNESプログラムのアセンブル | [Asar v1.91](https://github.com/RPGHacker/asar/tree/6a6dbdaed8cb773e583052ce4f66375bd896c3a1) | [HomebrewにApple Silicon版あり](https://formulae.brew.sh/formula/asar) | `asar191.zip` のCLIはx86-64 | [LGPL-3.0-or-later、DLLインターフェースには別ライセンス](https://github.com/RPGHacker/asar/blob/6a6dbdaed8cb773e583052ce4f66375bd896c3a1/LICENSE) · [公式リリース](https://github.com/RPGHacker/asar/releases/tag/v1.91) |
| PNGのゲーム機用タイル画像への変換 | [SuperFamiconv v0.12.0-beta4](https://github.com/Optiroc/SuperFamiconv/tree/ee30a652c4ec46cb3898f93535e02cf4e6b817c5) | 公式Universal版にarm64とx86_64を収録 | 公式win64 ZIPのCLIはx86-64 | [MIT](https://github.com/Optiroc/SuperFamiconv/blob/ee30a652c4ec46cb3898f93535e02cf4e6b817c5/LICENSE) · [公式リリース](https://github.com/Optiroc/SuperFamiconv/releases/tag/v0.12.0-beta4) |
