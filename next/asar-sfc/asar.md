# Asar 1.91 for ARM64

This community build contains Alcaro and the Asar contributors’ SNES assembler, its replaceable shared library (API 3.03), the upstream C, C# and Python bindings, editor integrations, and the HTML manual. On macOS the library is `bin/libasar.3.dylib`, with a linker alias `bin/libasar.dylib`. On Windows use `bin/asar.dll` and the import library `lib/asar.lib`. The source corresponds to [upstream v1.91](https://github.com/RPGHacker/asar/tree/6a6dbdaed8cb773e583052ce4f66375bd896c3a1).

Open `docs/manual/index.html` for the assembler syntax. Use a working copy of your ROM because the CLI updates it in place. On Windows use `bin/asar.exe`.

```sh
bin/asar patch.asm working.sfc
python3 source/package-tools.py asar --check-only .
python3 source/package-tools.py asar source ../rebuilt-asar
```

The second command assembles a generated 32 KiB ROM using the CLI and the packaged library independently and compares all output bytes. The third rebuilds offline from the bundled sources and runs all 94 upstream fixtures through both the CLI and the library. Use native ARM64 Python and CMake with Xcode Command Line Tools on macOS, or Visual Studio's ARM64 C++ desktop tools on Windows. `python` can replace `python3` on Windows. Upstream license terms, including LGPL-3.0-or-later and the separate DLL interface terms, are in `licenses/`.

## 日本語

Asar 1.91のARM64向けコミュニティビルドです。Alcaro氏と貢献者が開発したSNESアセンブラ、交換可能な共有ライブラリ（API 3.03）、C・C#・Pythonのバインディング、エディター設定、HTMLマニュアルを収録しています。macOSの共有ライブラリは `bin/libasar.3.dylib`、リンク用の別名は `bin/libasar.dylib` です。Windowsには `bin/asar.dll` とインポートライブラリ `lib/asar.lib` があります。[上流の固定版](https://github.com/RPGHacker/asar/tree/6a6dbdaed8cb773e583052ce4f66375bd896c3a1)

構文は `docs/manual/index.html` を参照してください。CLIは入力ROMを更新するため、作業用のコピーで上記の1行目を実行します。Windowsでの実行ファイル名は `bin/asar.exe` です。

2行目は生成した32 KiBのROMをCLIと配布物の共有ライブラリで個別にアセンブルし、結果を全バイト比較します。3行目は同梱ソースからオフラインで再ビルドし、CLIと共有ライブラリそれぞれに対して上流の94テストを実行します。ARM64ネイティブのPythonとCMakeに加え、macOSではXcode Command Line Tools、WindowsではVisual StudioのARM64 C++デスクトップ開発ツールを使用します。Windowsは `python3` を `python` に置き換えられます。LGPL-3.0-or-laterおよびDLLインターフェースの個別条件は `licenses/` に収録しています。
