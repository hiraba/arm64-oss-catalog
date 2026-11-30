# SuperFamiconv 0.12.0-beta4 for ARM64

SuperFamiconv converts artwork to console tile graphics, palettes and maps. This community build contains the native CLI for Apple Silicon or Windows on Arm. The upstream macOS Universal binary also supports Apple Silicon. The catalog adds a Windows ARM64 build. [Pinned upstream source](https://github.com/Optiroc/SuperFamiconv/tree/ee30a652c4ec46cb3898f93535e02cf4e6b817c5)

From the extracted directory, run these commands to convert a sample, check the existing binary, or rebuild offline. On Windows use `bin/superfamiconv.exe` and `python`. See `docs/upstream-README.md` for the console formats and all command-line options.

```sh
bin/superfamiconv convert -i fixtures/test_data/basic/rgba_flip.png -m map.bin -t tiles.bin
python3 source/package-tools.py superfamiconv --check-only .
python3 source/package-tools.py superfamiconv source ../rebuilt-superfamiconv
```

The check compares every byte of the map, tile graphics and palette with reference outputs from the upstream macOS Universal release, with and without mirrored tile reuse. The rebuild runs the upstream Rust tests and builds the release CLI against the vendored crate sources and Cargo.lock. Use a native ARM64 Rust toolchain supporting edition 2024, Python and the platform linker. Windows uses the `aarch64-pc-windows-msvc` Rust target and Visual Studio's ARM64 C++ tools. Licenses for the upstream MIT project, Rust and the bundled dependencies are in `licenses/`.

## 日本語

SuperFamiconvは画像をゲーム機向けのタイル・パレット・マップに変換するCLIです。Apple SiliconとWindows on Armそれぞれのネイティブ実行ファイルを配布します。上流のmacOS Universal版もApple Siliconに対応します。このカタログではWindows ARM64版を追加しました。[上流の固定ソース](https://github.com/Optiroc/SuperFamiconv/tree/ee30a652c4ec46cb3898f93535e02cf4e6b817c5)

展開したディレクトリで上の1行目を実行すると、同梱画像からマップとタイルを出力します。Windowsでは `bin/superfamiconv.exe` と `python` を使用します。機種や変換オプションの説明は `docs/upstream-README.md` にあります。

2行目はタイルの反転再利用を切り替えて2回変換し、マップ・タイル・パレットの全バイトが上流macOS Universal版で生成した参照データと一致することを確かめます。3行目は同梱した全crateのソースとCargo.lockを使い、上流テストとリリースビルドをオフラインで実行します。Rust 2024 edition対応のARM64ツールチェーン、Python、各OSのリンカーが必要です。WindowsはRustの `aarch64-pc-windows-msvc` ターゲットとVisual StudioのARM64 C++開発ツールを使用します。MITライセンスの本体、Rust、依存ライブラリの著作権表示は `licenses/` に収録しています。
