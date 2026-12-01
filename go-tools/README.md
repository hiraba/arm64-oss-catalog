# ARM64 command-line utilities

[日本語](#日本語)

Community builds of 30 projects. On December 1, 2026, the 54 Windows packages in the linked releases contained only Intel x86 or x86-64 executables. Three also shipped Intel-only macOS releases. For the other 27, the macOS link opens the upstream release with an Apple Silicon binary.

Each ZIP includes the executable, pinned upstream source, sources and licenses for linked Go modules, build metadata, and a native acceptance test. Download the ZIP for your OS and verify it against SHA256SUMS. Extract it and run the executable in a terminal. Git-based commands need Git, and Staticcheck needs Go. VHS recording and k3d cluster creation need additional upstream runtime dependencies. The table lists the operations exercised.

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/go-utilities-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/SHA256SUMS) · [Upstream architecture evidence](projects.json)

### Git

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [hub v2.14.2](https://github.com/mislav/hub/releases/tag/v2.14.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/hub-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/hub-macos-arm64.zip) | Generate the repository URL from its local remote |
| [git-wt v0.30.0](https://github.com/k1LoW/git-wt/releases/tag/v0.30.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/git-wt-windows-arm64.zip) | [Upstream](https://github.com/k1LoW/git-wt/releases/tag/v0.30.0) | Create a worktree and confirm its branch |
| [bit v1.1.2](https://github.com/chriswalz/bit/releases/tag/v1.1.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/bit-windows-arm64.zip) | [Upstream](https://github.com/chriswalz/bit/releases/tag/v1.1.2) | Resolve a local commit through the Git wrapper |
| [mani v0.32.1](https://github.com/alajmo/mani/releases/tag/v0.32.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mani-windows-arm64.zip) | [Upstream](https://github.com/alajmo/mani/releases/tag/v0.32.1) | List projects in a local workspace manifest |

### Text, data and templates

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [envsubst v1.4.3](https://github.com/a8m/envsubst/releases/tag/v1.4.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/envsubst-windows-arm64.zip) | [Upstream](https://github.com/a8m/envsubst/releases/tag/v1.4.3) | Expand an environment variable and a default |
| [goawk v1.32.0](https://github.com/benhoyt/goawk/releases/tag/v1.32.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/goawk-windows-arm64.zip) | [Upstream](https://github.com/benhoyt/goawk/releases/tag/v1.32.0) | Sum a column of numbers with AWK |
| [jp 0.2.1](https://github.com/jmespath/jp/releases/tag/0.2.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jp-windows-arm64.zip) | [Upstream](https://github.com/jmespath/jp/releases/tag/0.2.1) | Select a nested JSON value with JMESPath |
| [jj v1.9.2](https://github.com/tidwall/jj/releases/tag/v1.9.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jj-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jj-macos-arm64.zip) | Read a nested JSON array element |
| [dasel v3.11.2](https://github.com/TomWright/dasel/releases/tag/v3.11.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/dasel-windows-arm64.zip) | [Upstream](https://github.com/TomWright/dasel/releases/tag/v3.11.2) | Read YAML and emit a selected value as JSON |
| [minify v2.25.0](https://github.com/tdewolff/minify/releases/tag/v2.25.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/minify-windows-arm64.zip) | [Upstream](https://github.com/tdewolff/minify/releases/tag/v2.25.0) | Minify a CSS rule |
| [gomplate v5.3.1](https://github.com/hairyhenderson/gomplate/releases/tag/v5.3.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gomplate-windows-arm64.zip) | [Upstream](https://github.com/hairyhenderson/gomplate/releases/tag/v5.3.1) | Render a template with a local JSON data source |

### Developer tools

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [shfmt v3.14.1](https://github.com/mvdan/sh/releases/tag/v3.14.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/shfmt-windows-arm64.zip) | [Upstream](https://github.com/mvdan/sh/releases/tag/v3.14.1) | Format shell control flow |
| [gofumpt v0.12.0](https://github.com/mvdan/gofumpt/releases/tag/v0.12.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gofumpt-windows-arm64.zip) | [Upstream](https://github.com/mvdan/gofumpt/releases/tag/v0.12.0) | Format a Go function |
| [goimports-reviser v3.13.2](https://github.com/incu6us/goimports-reviser/releases/tag/v3.13.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/goimports-reviser-windows-arm64.zip) | [Upstream](https://github.com/incu6us/goimports-reviser/releases/tag/v3.13.2) | Sort Go imports and format a source file |
| [staticcheck 2026.2.2](https://github.com/dominikh/go-tools/releases/tag/2026.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/staticcheck-windows-arm64.zip) | [Upstream](https://github.com/dominikh/go-tools/releases/tag/2026.2.2) | Detect an unused Go symbol and check the corrected source |
| [mockgen v1.6.0](https://github.com/golang/mock/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mockgen-windows-arm64.zip) | [Upstream](https://github.com/golang/mock/releases/tag/v1.6.0) | Generate a Go mock from an interface |
| [go-junit-report v2.1.0](https://github.com/jstemmer/go-junit-report/releases/tag/v2.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/go-junit-report-windows-arm64.zip) | [Upstream](https://github.com/jstemmer/go-junit-report/releases/tag/v2.1.0) | Convert a Go test log to JUnit XML |

### Terminal and documentation

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [glow v3.0.0](https://github.com/charmbracelet/glow/releases/tag/v3.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/glow-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/glow/releases/tag/v3.0.0) | Render a Markdown heading |
| [gum v2.0.2](https://github.com/charmbracelet/gum/releases/tag/v2.0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gum-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/gum/releases/tag/v2.0.2) | Join two pieces of text horizontally |
| [freeze v0.2.2](https://github.com/charmbracelet/freeze/releases/tag/v0.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/freeze-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/freeze/releases/tag/v0.2.2) | Render Go code into an SVG image |
| [lf r42](https://github.com/gokcehan/lf/releases/tag/r42) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/lf-windows-arm64.zip) | [Upstream](https://github.com/gokcehan/lf/releases/tag/r42) | Start an isolated file-manager server and query it via IPC |
| [peco v0.6.0](https://github.com/peco/peco/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/peco-windows-arm64.zip) | [Upstream](https://github.com/peco/peco/releases/tag/v0.6.0) | Select multiple input lines in a terminal |
| [sequin v0.3.1](https://github.com/charmbracelet/sequin/releases/tag/v0.3.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/sequin-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/sequin/releases/tag/v0.3.1) | Decode an ANSI color sequence |
| [vhs v0.12.1](https://github.com/charmbracelet/vhs/releases/tag/v0.12.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/vhs-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/vhs/releases/tag/v0.12.1) | Create and validate a terminal recording script |

### Storage and backup

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [restic v0.20.0](https://github.com/restic/restic/releases/tag/v0.20.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/restic-windows-arm64.zip) | [Upstream](https://github.com/restic/restic/releases/tag/v0.20.0) | Initialize a repository, back up a file and restore its contents |
| [horcrux v0.2](https://github.com/jesseduffield/horcrux/releases/tag/v0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/horcrux-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/horcrux-macos-arm64.zip) | Recover a binary file from two of three fragments |
| [skate v1.1.0](https://github.com/charmbracelet/skate/releases/tag/v1.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/skate-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/skate/releases/tag/v1.1.0) | Write, read and delete a local key |
| [mc RELEASE.2025-08-13T08-35-41Z](https://github.com/minio/mc/releases/tag/RELEASE.2025-08-13T08-35-41Z) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mc-windows-arm64.zip) | [Upstream](https://github.com/minio/mc/releases/tag/RELEASE.2025-08-13T08-35-41Z) | Copy a local file and compare its contents |

### Networking and containers

| Upstream release | Windows ARM64 | macOS ARM64 | Functional test |
| --- | --- | --- | --- |
| [doggo v1.4.2](https://github.com/mr-karan/doggo/releases/tag/v1.4.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/doggo-windows-arm64.zip) | [Upstream](https://github.com/mr-karan/doggo/releases/tag/v1.4.2) | Resolve an A record using a loopback DNS fixture |
| [k3d v5.9.0](https://github.com/k3d-io/k3d/releases/tag/v5.9.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/k3d-windows-arm64.zip) | [Upstream](https://github.com/k3d-io/k3d/releases/tag/v5.9.0) | Generate a Kubernetes cluster configuration |

### Port changes

hub updates `golang.org/x/sys` for the Windows ARM64 system-call definitions. horcrux gains a Go module and restores its documented `bind` and directory forms. sequin skips terminal background detection when input or output is redirected. lf closes the IPC response before exiting, so remote shutdown completes cleanly on Windows. Other tools use the pinned upstream code and the ARM64 build recipe.

### Build and test

Use Git, Python 3.11+ and Go 1.27.4 on an ARM64 Mac or Windows machine. From this directory, replace PROJECT with an ID from the table. To run the packaged test, extract the ZIP first and pass its directory in place of UNPACKED.

```sh
python build.py PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```

## 日本語

30件のコミュニティビルドです。2026年12月1日に各公式リリースのWindows向け54パッケージを展開し、実行ファイルがすべてIntel x86またはx86-64であることを確認しました。macOS版もIntelのみだった3件はApple Silicon向けにビルドしました。ほかの27件のmacOS欄はApple Silicon版を配布している上流リリースへのリンクです。

ZIPには実行ファイル、固定した上流ソース、リンクしたGoモジュールのソースとライセンス、ビルド情報、機能試験を同梱しています。対象OSのZIPを取得し、SHA256SUMSと照合してから展開して端末で実行してください。Gitを使う操作にはGit、StaticcheckにはGoが必要です。VHSでの録画やk3dでのクラスタ起動には別途、上流指定の実行環境が必要です。各ツールで検証する操作は表に記載しています。

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/go-utilities-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/SHA256SUMS) · [Upstream architecture evidence](projects.json)

### Git

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [hub v2.14.2](https://github.com/mislav/hub/releases/tag/v2.14.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/hub-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/hub-macos-arm64.zip) | ローカルのリモート設定からリポジトリURLを生成 |
| [git-wt v0.30.0](https://github.com/k1LoW/git-wt/releases/tag/v0.30.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/git-wt-windows-arm64.zip) | [公式](https://github.com/k1LoW/git-wt/releases/tag/v0.30.0) | ワークツリーを作成しブランチを確認 |
| [bit v1.1.2](https://github.com/chriswalz/bit/releases/tag/v1.1.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/bit-windows-arm64.zip) | [公式](https://github.com/chriswalz/bit/releases/tag/v1.1.2) | Gitラッパーからローカルのコミットを特定 |
| [mani v0.32.1](https://github.com/alajmo/mani/releases/tag/v0.32.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mani-windows-arm64.zip) | [公式](https://github.com/alajmo/mani/releases/tag/v0.32.1) | 設定ファイルからプロジェクト一覧を表示 |

### テキスト・データ・テンプレート

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [envsubst v1.4.3](https://github.com/a8m/envsubst/releases/tag/v1.4.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/envsubst-windows-arm64.zip) | [公式](https://github.com/a8m/envsubst/releases/tag/v1.4.3) | 環境変数と既定値を展開 |
| [goawk v1.32.0](https://github.com/benhoyt/goawk/releases/tag/v1.32.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/goawk-windows-arm64.zip) | [公式](https://github.com/benhoyt/goawk/releases/tag/v1.32.0) | AWKで数値列を合計 |
| [jp 0.2.1](https://github.com/jmespath/jp/releases/tag/0.2.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jp-windows-arm64.zip) | [公式](https://github.com/jmespath/jp/releases/tag/0.2.1) | JMESPathでJSONの値を抽出 |
| [jj v1.9.2](https://github.com/tidwall/jj/releases/tag/v1.9.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jj-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/jj-macos-arm64.zip) | JSON配列から値を抽出 |
| [dasel v3.11.2](https://github.com/TomWright/dasel/releases/tag/v3.11.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/dasel-windows-arm64.zip) | [公式](https://github.com/TomWright/dasel/releases/tag/v3.11.2) | YAMLから値を選びJSONに変換 |
| [minify v2.25.0](https://github.com/tdewolff/minify/releases/tag/v2.25.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/minify-windows-arm64.zip) | [公式](https://github.com/tdewolff/minify/releases/tag/v2.25.0) | CSSを圧縮 |
| [gomplate v5.3.1](https://github.com/hairyhenderson/gomplate/releases/tag/v5.3.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gomplate-windows-arm64.zip) | [公式](https://github.com/hairyhenderson/gomplate/releases/tag/v5.3.1) | ローカルのJSONを使ってテンプレートを展開 |

### 開発ツール

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [shfmt v3.14.1](https://github.com/mvdan/sh/releases/tag/v3.14.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/shfmt-windows-arm64.zip) | [公式](https://github.com/mvdan/sh/releases/tag/v3.14.1) | シェルスクリプトの条件分岐を整形 |
| [gofumpt v0.12.0](https://github.com/mvdan/gofumpt/releases/tag/v0.12.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gofumpt-windows-arm64.zip) | [公式](https://github.com/mvdan/gofumpt/releases/tag/v0.12.0) | Goの関数定義を整形 |
| [goimports-reviser v3.13.2](https://github.com/incu6us/goimports-reviser/releases/tag/v3.13.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/goimports-reviser-windows-arm64.zip) | [公式](https://github.com/incu6us/goimports-reviser/releases/tag/v3.13.2) | Goのimportを並べ替えてソースを整形 |
| [staticcheck 2026.2.2](https://github.com/dominikh/go-tools/releases/tag/2026.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/staticcheck-windows-arm64.zip) | [公式](https://github.com/dominikh/go-tools/releases/tag/2026.2.2) | 未使用のGoシンボルを検出し、修正後に再解析 |
| [mockgen v1.6.0](https://github.com/golang/mock/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mockgen-windows-arm64.zip) | [公式](https://github.com/golang/mock/releases/tag/v1.6.0) | Goのインターフェースからモックを生成 |
| [go-junit-report v2.1.0](https://github.com/jstemmer/go-junit-report/releases/tag/v2.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/go-junit-report-windows-arm64.zip) | [公式](https://github.com/jstemmer/go-junit-report/releases/tag/v2.1.0) | GoのテストログをJUnit XMLに変換 |

### 端末・ドキュメント

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [glow v3.0.0](https://github.com/charmbracelet/glow/releases/tag/v3.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/glow-windows-arm64.zip) | [公式](https://github.com/charmbracelet/glow/releases/tag/v3.0.0) | Markdownの見出しを描画 |
| [gum v2.0.2](https://github.com/charmbracelet/gum/releases/tag/v2.0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/gum-windows-arm64.zip) | [公式](https://github.com/charmbracelet/gum/releases/tag/v2.0.2) | 文字列を横に連結 |
| [freeze v0.2.2](https://github.com/charmbracelet/freeze/releases/tag/v0.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/freeze-windows-arm64.zip) | [公式](https://github.com/charmbracelet/freeze/releases/tag/v0.2.2) | GoのコードをSVG画像に変換 |
| [lf r42](https://github.com/gokcehan/lf/releases/tag/r42) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/lf-windows-arm64.zip) | [公式](https://github.com/gokcehan/lf/releases/tag/r42) | ファイルマネージャーのサーバーを起動しIPCで照会 |
| [peco v0.6.0](https://github.com/peco/peco/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/peco-windows-arm64.zip) | [公式](https://github.com/peco/peco/releases/tag/v0.6.0) | 端末で入力行を複数選択 |
| [sequin v0.3.1](https://github.com/charmbracelet/sequin/releases/tag/v0.3.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/sequin-windows-arm64.zip) | [公式](https://github.com/charmbracelet/sequin/releases/tag/v0.3.1) | ANSIカラーシーケンスを解析 |
| [vhs v0.12.1](https://github.com/charmbracelet/vhs/releases/tag/v0.12.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/vhs-windows-arm64.zip) | [公式](https://github.com/charmbracelet/vhs/releases/tag/v0.12.1) | 端末録画スクリプトを生成して構文を検証 |

### ストレージ・バックアップ

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [restic v0.20.0](https://github.com/restic/restic/releases/tag/v0.20.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/restic-windows-arm64.zip) | [公式](https://github.com/restic/restic/releases/tag/v0.20.0) | リポジトリの初期化、バックアップ、ファイルの復元 |
| [horcrux v0.2](https://github.com/jesseduffield/horcrux/releases/tag/v0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/horcrux-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/horcrux-macos-arm64.zip) | 3分割したバイナリを2片から復元 |
| [skate v1.1.0](https://github.com/charmbracelet/skate/releases/tag/v1.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/skate-windows-arm64.zip) | [公式](https://github.com/charmbracelet/skate/releases/tag/v1.1.0) | ローカルストアでキーの保存・取得・削除 |
| [mc RELEASE.2025-08-13T08-35-41Z](https://github.com/minio/mc/releases/tag/RELEASE.2025-08-13T08-35-41Z) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/mc-windows-arm64.zip) | [公式](https://github.com/minio/mc/releases/tag/RELEASE.2025-08-13T08-35-41Z) | MinIO Clientでローカルファイルをコピーし内容を照合 |

### ネットワーク・コンテナ

| 上流リリース | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [doggo v1.4.2](https://github.com/mr-karan/doggo/releases/tag/v1.4.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/doggo-windows-arm64.zip) | [公式](https://github.com/mr-karan/doggo/releases/tag/v1.4.2) | ローカルのDNSサーバーに問い合わせてAレコードを検証 |
| [k3d v5.9.0](https://github.com/k3d-io/k3d/releases/tag/v5.9.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/go-utilities-arm64-2026.12.1/k3d-windows-arm64.zip) | [公式](https://github.com/k3d-io/k3d/releases/tag/v5.9.0) | Kubernetesクラスタの設定ファイルを生成 |

### 移植時の変更

hubはWindows ARM64のシステムコール定義を含む版に `golang.org/x/sys` を更新しました。horcruxにはGoモジュールを追加し、上流READMEにある `bind` とディレクトリ指定による復元を修正しました。sequinは入出力が端末以外の場合に端末背景色の問い合わせを省きます。lfは終了前にIPCの応答を閉じ、Windowsでリモート終了を正常に完了できるようにしました。ほかのツールは固定した上流ソースをARM64向けにビルドします。

### ビルドと試験

ARM64のMacまたはWindowsでGit、Python 3.11以上、Go 1.27.4を使用します。このディレクトリでPROJECTを表のIDに置き換えてください。ZIPの試験は展開後、UNPACKEDに展開先を指定して実行します。

```sh
python build.py PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```
