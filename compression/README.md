# ディスクイメージの圧縮

## maxcso

ISOディスクイメージを圧縮CSOに変換するCLI。ISCライセンス。公式v1.13.0のWindows用アーカイブを調べると、maxcso32.exeはx86、maxcso.exeはx86-64だった。このリリースの配布一覧にはmacOS版がない。[公式リリース](https://github.com/unknownbrackets/maxcso/releases/tag/v1.13.0) · [ソースとビルド手順](https://github.com/unknownbrackets/maxcso/tree/80e6e8349814dd5c96e6504140d09afd4ecde1fe)

Apple SiliconとWindows ARM64が移植候補。動作確認は自作したテスト用イメージをCSOへ圧縮して展開し、元のISOとSHA-256が一致するかで判定できる。
