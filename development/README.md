# Developer tools

[日本語](#日本語)

For current catalog builds and verified operations, see the [ARM64 results](../README.md). The upstream release survey follows.

## WABT

**Assemble and inspect WebAssembly** — Windows candidate, Mac arm64 ships.

Apache-2.0. The official desktop archives include macos-arm64 and windows-x64. The WASI archive targets a WebAssembly runtime. Check a Windows ARM64 build by compiling a small WAT module with wat2wasm, validating it with wasm-validate and reading it back with wasm2wat. [Release 1.0.42](https://github.com/WebAssembly/wabt/releases/tag/1.0.42) · [Pinned source](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48)

## 日本語

カタログで配布する版と動作試験の結果は[ARM64対応表](../README.md#日本語)に掲載しています。以下は移植前に調査した公式リリースの記録です。

開発ツール

### WABT

**WebAssemblyをアセンブル・確認** — Windows候補。Macは公式ARM64版あり。

Apache-2.0。公式デスクトップ配布にはmacos-arm64とwindows-x64がある。WASI用アーカイブの実行先はWebAssemblyランタイム。Windows ARM64版では小さなWATをwat2wasmでコンパイルし、wasm-validateで検証してからwasm2watで読み戻す。 [公式リリース 1.0.42](https://github.com/WebAssembly/wabt/releases/tag/1.0.42) · [固定したソース](https://github.com/WebAssembly/wabt/tree/ff0ef7e0009402740c805a9744c09b05be063e48)
