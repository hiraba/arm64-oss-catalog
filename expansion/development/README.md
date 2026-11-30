# Game development toolchains

[日本語](#日本語)

| Tool | Included programs and purpose | Upstream release inspected |
| --- | --- | --- |
| RGBDS 1.0.4 | `rgbasm`, `rgblink`, `rgbfix` and `rgbgfx` build and finish Game Boy ROMs and convert tiles. | Windows x86 and x64. The official Mac ZIP includes Intel and Apple Silicon. [Release](https://github.com/gbdev/rgbds/releases/tag/v1.0.4) |
| WLA DX 10.8 | 20 CPU-specific assemblers, the `wlalink` linker and `wlab` binary-to-assembly tool for retro consoles. | Windows x86 and x64 builds, plus an Amiga archive. [Release](https://github.com/vhelin/wla-dx/releases/tag/v10.8) |
| SjASMPlus 1.24.1 | Z80 and Z80N assembly with built-in Lua scripting. | The Windows ZIP contains an x86 executable. [Release](https://github.com/z00m128/sjasmplus/releases/tag/v1.24.1) |

Run the programs from `bin/`. Use Python 3.9+, Curl, Clang/Clang++, CMake 3.27+ and Ninja to rebuild. RGBDS also needs Bison 3.x and awk. On macOS install Homebrew Bison. On Windows use an MSYS2 CLANGARM64 shell, native ARM64 Python and the MSYS2 `bison` package. Run the following from the catalog, substituting `rgbds`, `wla-dx` or `sjasmplus`. In an extracted distribution replace `expansion/development/` with `rebuild/`. The bundled source archives support offline rebuilds once the build tools are installed.

```sh
python3 expansion/development/build.py rgbds ./built-rgbds
python3 expansion/development/build.py rgbds ./built-rgbds --check-only
```

The RGBDS test links machine code, fixes the ROM header and round-trips a four-shade PNG through Game Boy tile data. RGBDS statically links the bundled PNG and compression libraries. WLA DX resolves a 6502 subroutine address in an 8 KiB ROM. SjASMPlus assembles a Z80 branch over a byte emitted by Lua. Each check compares the resulting bytes and checks the architecture of every included executable.

The application sources are pinned by SHA-256. Each package records its upstream Git commit in `SOURCE_COMMIT` and its input digests in `source/SHA256SUMS`. RGBDS uses MIT, WLA DX uses GPL-2.0-or-later and SjASMPlus uses BSD-3-Clause. Third-party notices are in `licenses/`. SjASMPlus uses its official DFSG source archive with the matching bundled Lua sources. [RGBDS sources](https://github.com/gbdev/rgbds/tree/f7b8207322aa9e3714ef0d98d01989f320103026) · [WLA DX sources](https://github.com/vhelin/wla-dx/tree/887e74809d26d4f58130e62ae525f1c29790b490) · [SjASMPlus sources](https://github.com/z00m128/sjasmplus/tree/ccc7c1747cead633fe82ae9a0922254683e5bc90)

## 日本語

| ツール | 同梱プログラムと用途 | 調査した公式配布 |
| --- | --- | --- |
| RGBDS 1.0.4 | Game Boy用のアセンブラ、リンカー、ROMヘッダー調整、タイル変換の4コマンドを収録。 | Windowsはx86・x64。公式Mac版にはIntelとApple Siliconを収録。[公式版](https://github.com/gbdev/rgbds/releases/tag/v1.0.4) |
| WLA DX 10.8 | レトロゲーム機向けのCPU別アセンブラ20種類、リンカー `wlalink`、バイナリをアセンブリに変換する `wlab` を収録。 | Windowsはx86・x64。Amiga用も配布。[公式版](https://github.com/vhelin/wla-dx/releases/tag/v10.8) |
| SjASMPlus 1.24.1 | Luaを内蔵したZ80・Z80Nアセンブラ。 | Windows ZIP内の実行ファイルはx86。[公式版](https://github.com/z00m128/sjasmplus/releases/tag/v1.24.1) |

実行ファイルは `bin/` にあります。再ビルドにはPython 3.9以降、Curl、Clang・Clang++、CMake 3.27以降、Ninjaを使用します。RGBDSにはBison 3系とawkも必要です。MacではHomebrewのBison、WindowsではMSYS2 CLANGARM64シェル、ネイティブARM64 PythonとMSYS2の `bison` を使用してください。上の例で `rgbds` を対象のIDに置き換えられます。配布物の再ビルド時は、スクリプトの先頭パスを `rebuild/` に変えてください。ビルド用ツールを導入済みなら同梱ソースからオフラインで再ビルドできます。

RGBDSでは命令のリンク、ROMヘッダー修正、4階調PNGとタイルデータの往復変換を検証します。PNGと圧縮ライブラリは静的リンクします。WLA DXは8 KiBの6502 ROMでサブルーチンのアドレス解決を、SjASMPlusはLuaが出力したデータを飛び越えるZ80分岐を検証します。出力バイトと全プログラムのCPU形式をチェックします。

ソースのコミットは `SOURCE_COMMIT`、SHA-256は `source/SHA256SUMS` に記録しています。RGBDSはMIT、WLA DXはGPL-2.0-or-later、SjASMPlusはBSD-3-Clauseです。第三者の著作権表示は `licenses/` に収録します。SjASMPlusは公式DFSG版ソースに同じ版のLuaソースを組み合わせています。
