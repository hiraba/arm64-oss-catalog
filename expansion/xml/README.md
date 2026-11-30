# Expat 2.11.0 · xmlwf

Validate or normalize XML with the Expat parser. Run `bin/xmlwf input.xml` on macOS or `.\bin\xmlwf.exe input.xml` in PowerShell. Valid input returns 0. An XML syntax error returns 2.

The official release supplies win32 and win64 packages. The PE machine fields of their `Bin/xmlwf.exe` are 0x014c (i386) and 0x8664 (AMD64). This port builds a standalone ARM64 executable with Expat linked statically. It checks the output architecture, normalizes a UTF-8 document with an entity, and rejects a mismatched end tag. [Upstream release and source](https://github.com/libexpat/libexpat/releases/tag/R_2_11_0)

With Python 3, CMake, Ninja, Clang and tar, run `python3 build.py expat out` from this directory (Windows uses the MSYS2 CLANGARM64 environment). In an extracted release, run `python3 source/build.py expat rebuilt` to use the bundled source offline. Expat's MIT license is included.

## 日本語

ExpatのXML検査ツールです。Macでは `bin/xmlwf input.xml`、PowerShellでは `.\bin\xmlwf.exe input.xml` を実行します。正しいXMLの終了コードは0、構文エラーは2です。

公式Windows版2種類の実行形式はi386・AMD64でした。今回の版はExpatを静的リンクしています。ARM64形式の確認に加え、日本語と実体参照を含むXMLの正規化、終了タグを誤った文書の検出をテストします。[公式リリース](https://github.com/libexpat/libexpat/releases/tag/R_2_11_0)

ビルドにはPython 3、CMake、Ninja、Clang、tarを使用します。WindowsではMSYS2のCLANGARM64環境で実行してください。配布物に含まれる `source/build.py` とソースアーカイブを使い、`python3 source/build.py expat rebuilt` でオフライン再ビルドできます。
