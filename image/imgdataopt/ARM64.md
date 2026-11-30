# imgdataopt ARM64版

不透明なPNG画像やバイナリPNM画像から、使われている色数や階調に合わせたPNGを作成するコマンドラインツール。配布候補版は `0.1.0-rc.1`。Apple Silicon版はmacOS 11以降、Windows版はWindows 11 on Armを対象にしている。

## 配布ファイルで試す

OSに合うZIPを展開し、そのディレクトリで次のコマンドを実行する。

| OS | サンプル画像の変換 |
| --- | --- |
| macOS | `./imgdataopt example.ppm example.png` |
| Windows（PowerShell） | `.\imgdataopt.exe example.ppm example.png` |

手持ちの画像では別の出力ファイル名を指定する。パレットの透明度、ICCプロファイル、メタデータは失われる。アルファチャンネル付きPNG、16ビットPNG、インターレースPNGは対象外。オプションの一覧は `--help`、移植版のバージョンは `--version` で確認できる。

## ソースからビルドする

MacではXcode Command Line Toolsを使用する。Windows版のクロスビルドにはLLVM-MinGWのmacOS UCRT版を使い、展開した `bin` ディレクトリをPATHに追加する。[使用したLLVM-MinGW](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261117)

```sh
make macos-arm64
make windows-arm64
python3 tests/verify.py dist/macos-arm64/imgdataopt
bash png_test/png_test.sh "$PWD/dist/macos-arm64/imgdataopt"
```

Windows上ではソースディレクトリから `python tests/verify.py dist/windows-arm64/imgdataopt.exe` で同じ照合ができる。配布ZIPを使う場合は、引数に展開したexeのパスを指定する。

## 検証と配布

- Apple Silicon実機で上流のPNGテスト40件が成功。さらに40枚をPNGへ再変換し、すべて公式Intel版の出力とSHA-256が一致した。
- Windows 11 ARM64のGitHubランナーで配布ZIP内のexeを実行し、40画像の結果が公式Intel版と一致した。日本語・絵文字を含むファイル名の往復変換も成功した。[両OSのテスト実行記録](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46434330342)
- `scripts/package.sh` はGitのHEADから両OSのZIP、対応するソース、ライセンス、検証用チェックサムを作成する。再ビルドには各ZIP内の `source.tar.gz` を使える。macOS版はアドホック署名、Windows版は未署名。

[元になったソースとライセンス](NOTICE.md)
