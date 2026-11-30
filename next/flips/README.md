# Floating IPS v198

Create and apply IPS and BPS patches using `bin/flips` (macOS) or `bin/flips.exe` (Windows). Use the separate `bin/FlipsGUI.exe` on Windows to select your files in the native dialogs. Supply original and edited files you have permission to use.

```sh
bin/flips --create --bps original.bin edited.bin changes.bps
bin/flips --apply changes.bps original.bin restored.bin
```

In PowerShell replace `bin/flips` with `.\bin\flips.exe`. Both packages contain the pinned source, build recipe and licenses. The Windows console entry point uses Flips' Unicode Win32 file backend. The source archive excludes the optional Firefox profile-guided optimization fixtures. The shipped build uses Clang at `-O2`. [Upstream v198](https://github.com/Sir-Walrus/Flips/tree/359d414cff73b3e0400871d3c288a59b36564834)

Run `python3 source/build.py ../rebuilt-flips` to rebuild the unpacked release offline. Use a native ARM64 Python and Clang with the Xcode command line tools on Mac, or MSYS2 CLANGARM64 Clang and llvm-windres on Windows. To test an extracted release from its root, run `python3 source/build.py . --check-only`.

## 日本語

IPS・BPS形式の差分を作成・適用できます。macOSでは `bin/flips`、WindowsのPowerShellでは `.\bin\flips.exe` を使います。Windowsでは `bin/FlipsGUI.exe` を起動するとダイアログからファイルを選べます。

```powershell
.\bin\flips.exe --create --bps original.bin edited.bin changes.bps
.\bin\flips.exe --apply changes.bps original.bin restored.bin
```

両配布物に固定ソース、ビルド手順、ライセンスを同梱しています。Windowsのコンソール版は日本語名を扱えるWin32ファイルAPIを使います。コンパイルにはClangの `-O2` を使用しました。上流の性能測定用Firefoxデータは配布ソースから除外しています。[上流のソース](https://github.com/Sir-Walrus/Flips/tree/359d414cff73b3e0400871d3c288a59b36564834)

展開先で `python3 source/build.py ../rebuilt-flips` を実行するとオフラインで再ビルドできます。MacはARM64版PythonとXcode Command Line Tools、WindowsはMSYS2 CLANGARM64版のPython、Clang、llvm-windresを使います。展開済みのプログラムだけを試験するには `python3 source/build.py . --check-only` を実行してください。
