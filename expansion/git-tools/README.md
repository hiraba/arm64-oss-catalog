# delta 0.23.0 for ARM64

delta highlights Git patches and provides an interactive Git client. The catalog builds it for Windows ARM64 and Apple Silicon. The upstream 0.23.0 release supplies an x86-64 Windows executable and an Apple Silicon download. The Windows ZIP listed upstream contains a PE machine type of 0x8664. [Upstream release and assets](https://github.com/dandavison/delta/releases/tag/0.23.0)

Extract the package. In a Git working tree, run `git diff --no-color | ./delta --paging=never` on macOS or `git diff --no-color | .\delta.exe --paging=never` in PowerShell. Start `delta tui` from an interactive terminal after putting the executable on your PATH.

Build with native Python, Cargo, rustc and a native C/C++ toolchain. On macOS install Xcode command line tools. On Windows use the ARM64 MSVC Rust toolchain and Visual Studio Build Tools with the ARM64 C++ components and Windows SDK. Use a rustup distribution containing Rust's copyright and license notices. Cargo downloads the dependencies in the upstream lockfile from crates.io on the first build.

```text
python3 build.py delta ./out
python3 build.py delta ./out --check-only
```

Use `python` on Windows. In a downloaded package, the recipe is `source/build.py`. Pass the extracted package directory to `--check-only` to inspect the CPU architecture, run the version and TUI help commands, and verify that adding terminal colors preserves a complete Git patch. This check runs offline and requires Python. On macOS it also uses lipo and otool from the developer tools. Interactive TUI operation requires a terminal and is outside the automated check.

The package contains the MIT-licensed project at commit `45e0bfab569bde6fe90c73d0357cd3c91acbe66e`, the lockfile, and the original, checksum-verified crate source archives used by the build for its target and build host. `source/crates.tsv` lists their digests and declared licenses. `licenses/` contains upstream notices, syntax/theme acknowledgements and Rust standard-library credits. The complete original source archives also retain embedded notices. To rebuild with an empty Cargo cache, provide access to crates.io. [Pinned source](https://github.com/dandavison/delta/tree/45e0bfab569bde6fe90c73d0357cd3c91acbe66e)

The executable links ansi_colours 1.2.2 under LGPL-3.0-or-later. Its text is in `licenses/crates/ansi_colours-1.2.2.txt`, and the GPLv3 text is in `licenses/rust/GPL-3.0-or-later.txt`. You may modify that library and rebuild delta with it. Extract the delta archive and `source/crates/ansi_colours-1.2.2.crate` into neighboring directories, edit the crate, then run the following in the delta source directory. Substitute your target triple and use the same native toolchain as above. Cargo updates the local lockfile to record the replacement.

```text
cargo build --release --target aarch64-apple-darwin --features git2/vendored-libgit2 --config 'patch.crates-io.ansi_colours.path="../ansi_colours-1.2.2"'
```

## 日本語

delta は Git の差分を色分けし、ターミナルで対話式の Git クライアントも使えるツールです。カタログでは Windows ARM64 と Apple Silicon 用にビルドします。上流の 0.23.0 は Windows 向けに x86-64 版、macOS 向けに Apple Silicon 版を配布しています。[公式リリース](https://github.com/dandavison/delta/releases/tag/0.23.0)

展開後、Git の作業ツリーで macOS は `git diff --no-color | ./delta --paging=never`、Windows の PowerShell は `git diff --no-color | .\delta.exe --paging=never` を実行します。実行ファイルを PATH に追加すると、端末で `delta tui` が使えます。

再ビルドにはネイティブ版 Python、Cargo、rustc、C/C++ コンパイラが必要です。macOS では Xcode Command Line Tools、Windows では ARM64 MSVC 用 Rust と Visual Studio Build Tools の ARM64 C++ コンポーネント、Windows SDK を使います。著作権表示とライセンスを含む rustup 配布版を使用してください。Cargo キャッシュが空の場合、crates.io への接続が必要です。

```text
python3 build.py delta ./out
python3 build.py delta ./out --check-only
```

Windows では `python` を使います。配布物内のレシピは `source/build.py` です。`--check-only` に展開先を渡すと、CPU 形式、バージョン、TUI のヘルプ、Git 差分全体の色付けと内容の一致をオフラインで検査します。検査には Python と、macOS では lipo、otool が必要です。対話式 TUI の操作は端末で個別に確認してください。

`source/` に固定した上流ソース、Cargo.lock、当該 OS のビルドで実際に使用したクレートの原本を同梱します。`source/crates.tsv` には各クレートのライセンス表記と SHA-256、`licenses/` にはライセンス・著作権表示、構文・テーマのクレジット、Rust 標準ライブラリの表示が入っています。[固定ソース](https://github.com/dandavison/delta/tree/45e0bfab569bde6fe90c73d0357cd3c91acbe66e)

実行ファイルがリンクする ansi_colours 1.2.2 のライセンスは LGPL-3.0-or-later です。条文は `licenses/crates/ansi_colours-1.2.2.txt`、GPLv3 本文は `licenses/rust/GPL-3.0-or-later.txt` にあります。同梱ソースから改変版ライブラリとリンクできます。delta のアーカイブと `source/crates/ansi_colours-1.2.2.crate` を隣り合うディレクトリに展開し、ライブラリを編集します。delta のソースディレクトリで英語節の Cargo コマンドを実行してください。Windows のターゲット名は `aarch64-pc-windows-msvc` です。
