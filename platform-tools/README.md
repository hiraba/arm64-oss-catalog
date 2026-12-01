# ARM64 platform and development tools

[日本語](#日本語)

These 30 upstream projects shipped Intel-only Windows executables in the releases checked on December 1, 2026. We inspected the executable headers inside 43 official Windows packages. This catalog supplies native Windows ARM64 builds for all 30 and native macOS ARM64 builds for the 7 projects whose Mac downloads were also Intel-only.

Download the ZIP for your OS, compare its SHA-256 with the release manifest, and extract it before running the program. Each ZIP includes the executable, pinned sources, license notices, build recipe and a functional test. The table links to upstream Apple Silicon downloads where available.

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/platform-tools-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/SHA256SUMS) · [CPU evidence](projects.json)

### Kubernetes and containers

| Project and upstream version | Windows ARM64 | macOS ARM64 | Tested operation |
| --- | --- | --- | --- |
| [kompose v1.39.0](https://github.com/kubernetes/kompose/releases/tag/v1.39.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kompose-windows-arm64.zip) | [Upstream](https://github.com/kubernetes/kompose/releases/tag/v1.39.0) | Convert Compose into a Deployment and Service |
| [kind v0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kind-windows-arm64.zip) | [Upstream](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) | List and deduplicate clusters from a Docker CLI fixture |
| [krew v0.5.0](https://github.com/kubernetes-sigs/krew/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/krew-windows-arm64.zip) | [Upstream](https://github.com/kubernetes-sigs/krew/releases/tag/v0.5.0) | Read a locally installed plugin receipt |
| [kubectl-tree v0.6.0](https://github.com/ahmetb/kubectl-tree/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubectl-tree-windows-arm64.zip) | [Upstream](https://github.com/ahmetb/kubectl-tree/releases/tag/v0.6.0) | Resolve parent and child Pods using a loopback Kubernetes API |
| [kubectl-foreach v0.3.0](https://github.com/ahmetb/kubectl-foreach/releases/tag/v0.3.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubectl-foreach-windows-arm64.zip) | [Upstream](https://github.com/ahmetb/kubectl-foreach/releases/tag/v0.3.0) | Select a context and forward a command to a fixture kubectl |
| [kubeval v0.16.1](https://github.com/instrumenta/kubeval/releases/tag/v0.16.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeval-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeval-macos-arm64.zip) | Validate and reject manifests against a local JSON schema |
| [kubeseal v0.41.2](https://github.com/bitnami/sealed-secrets/releases/tag/v0.41.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeseal-windows-arm64.zip) | [Upstream](https://github.com/bitnami/sealed-secrets/releases/tag/v0.41.2) | Seal and recover a Secret with a temporary certificate and key |
| [polaris v10.2.7](https://github.com/FairwindsOps/polaris/releases/tag/v10.2.7) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/polaris-windows-arm64.zip) | [Upstream](https://github.com/FairwindsOps/polaris/releases/tag/v10.2.7) | Audit a local Pod specification and inspect its JSON report |
| [helm-unittest v1.3.0](https://github.com/helm-unittest/helm-unittest/releases/tag/v1.3.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/helm-unittest-windows-arm64.zip) | [Upstream](https://github.com/helm-unittest/helm-unittest/releases/tag/v1.3.0) | Render a local Helm chart and check the object name |
| [container-structure-test v1.22.1](https://github.com/GoogleContainerTools/container-structure-test/releases/tag/v1.22.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/container-structure-test-windows-arm64.zip) | [Upstream](https://github.com/GoogleContainerTools/container-structure-test/releases/tag/v1.22.1) | Check file contents with the host driver and local image metadata |
| [tk v0.40.2](https://github.com/grafana/tanka/releases/tag/v0.40.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tk-windows-arm64.zip) | [Upstream](https://github.com/grafana/tanka/releases/tag/v0.40.2) | Format a Jsonnet expression with Grafana Tanka |
| [jb v0.6.0](https://github.com/jsonnet-bundler/jsonnet-bundler/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/jb-windows-arm64.zip) | [Upstream](https://github.com/jsonnet-bundler/jsonnet-bundler/releases/tag/v0.6.0) | Initialize a Jsonnet dependency manifest |

### Databases and geospatial data

| Project and upstream version | Windows ARM64 | macOS ARM64 | Tested operation |
| --- | --- | --- | --- |
| [dbmate v2.38.2](https://github.com/amacneil/dbmate/releases/tag/v2.38.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/dbmate-windows-arm64.zip) | [Upstream](https://github.com/amacneil/dbmate/releases/tag/v2.38.2) | Migrate a SQLite database and verify its new table |
| [tbls v1.97.0](https://github.com/k1LoW/tbls/releases/tag/v1.97.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tbls-windows-arm64.zip) | [Upstream](https://github.com/k1LoW/tbls/releases/tag/v1.97.0) | Inspect a SQLite database and list its tables |
| [trdsql v1.2.3](https://github.com/noborus/trdsql/releases/tag/v1.2.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/trdsql-windows-arm64.zip) | [Upstream](https://github.com/noborus/trdsql/releases/tag/v1.2.3) | Aggregate a CSV column with SQL |
| [tile38-server 1.38.0](https://github.com/tidwall/tile38/releases/tag/1.38.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tile38-server-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tile38-server-macos-arm64.zip) | Store and retrieve coordinates from the running Tile38 server |

### Development and testing

| Project and upstream version | Windows ARM64 | macOS ARM64 | Tested operation |
| --- | --- | --- | --- |
| [devd v0.9](https://github.com/cortesi/devd/releases/tag/v0.9) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/devd-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/devd-macos-arm64.zip) | Serve a file over HTTP and compare the downloaded bytes |
| [modd v0.8](https://github.com/cortesi/modd/releases/tag/v0.8) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/modd-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/modd-macos-arm64.zip) | Run a command using the bundled shell interpreter |
| [pt v2.2.0](https://github.com/monochromegane/the_platinum_searcher/releases/tag/v2.2.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pt-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pt-macos-arm64.zip) | Search a directory for matching text with the Platinum Searcher |
| [grpcui v1.5.4](https://github.com/fullstorydev/grpcui/releases/tag/v1.5.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/grpcui-windows-arm64.zip) | [Upstream](https://github.com/fullstorydev/grpcui/releases/tag/v1.5.4) | Open the web UI for a local proto service over a loopback HTTP/2 connection |
| [runn v1.11.2](https://github.com/k1LoW/runn/releases/tag/v1.11.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/runn-windows-arm64.zip) | [Upstream](https://github.com/k1LoW/runn/releases/tag/v1.11.2) | Execute a runbook assertion and read the JSON result |
| [gotestfmt v2.5.0](https://github.com/GoTestTools/gotestfmt/releases/tag/v2.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/gotestfmt-windows-arm64.zip) | [Upstream](https://github.com/GoTestTools/gotestfmt/releases/tag/v2.5.0) | Format an actual Go test log for GitHub Actions |
| [soft v0.12.4](https://github.com/charmbracelet/soft-serve/releases/tag/v0.12.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/soft-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/soft-serve/releases/tag/v0.12.4) | Migrate the Soft Serve database and inspect its SQLite schema |
| [chamber v3.1.5](https://github.com/segmentio/chamber/releases/tag/v3.1.5) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/chamber-windows-arm64.zip) | [Upstream](https://github.com/segmentio/chamber/releases/tag/v3.1.5) | Forward a process through Chamber's null backend |

### Documents, images and terminal tools

| Project and upstream version | Windows ARM64 | macOS ARM64 | Tested operation |
| --- | --- | --- | --- |
| [pup v0.4.0](https://github.com/ericchiang/pup/releases/tag/v0.4.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pup-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pup-macos-arm64.zip) | Extract a matching HTML element using a CSS selector |
| [triangle v2.0.0](https://github.com/esimov/triangle/releases/tag/v2.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/triangle-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/triangle-macos-arm64.zip) | Generate a triangulated SVG from a PNG |
| [s v0.8.1](https://github.com/zquestz/s/releases/tag/v0.8.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/s-windows-arm64.zip) | [Upstream](https://github.com/zquestz/s/releases/tag/v0.8.1) | Generate a search URL without opening a browser |
| [melt v0.6.2](https://github.com/charmbracelet/melt/releases/tag/v0.6.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/melt-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/melt/releases/tag/v0.6.2) | Check an upstream mnemonic vector and run the native key-restoration test |
| [pop v0.5.0](https://github.com/charmbracelet/pop/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pop-windows-arm64.zip) | [Upstream](https://github.com/charmbracelet/pop/releases/tag/v0.5.0) | Deliver a message to an isolated SMTP fixture |
| [deck v1.24.5](https://github.com/k1LoW/deck/releases/tag/v1.24.5) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/deck-windows-arm64.zip) | [Upstream](https://github.com/k1LoW/deck/releases/tag/v1.24.5) | Test Markdown parsing at build time and diagnose a missing credential locally |

### Building and testing

From the catalog root, use Go 1.27.4, Git and Python 3.11+ on native ARM64 hardware. Windows builds of dbmate and tbls use the 20261117 ARM64 llvm-mingw UCRT toolchain for SQLite. Put its bin directory on PATH. The packaged build.py can be rerun from the recipe directory without the catalog option. Tests for particular programs also use Go, Git, OpenSSL or OpenSSH. Kubernetes, cloud and SMTP fixtures run locally. See the table for the exact test scope.

```sh
python go-tools/build.py --catalog platform-tools PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```

## 日本語

2026年12月1日時点で公式Windows版の実行ファイルがIntel向けのみだった30件を収録しています。公式Windows配布物43個を展開し、実行ファイルのCPU型を確認しました。全30件のWindows ARM64版と、Macの公式配布もIntel向けだけだった7件のApple Silicon版を用意しています。

対象OSのZIPをダウンロードしてSHA-256を照合し、展開してから実行してください。各ZIPには実行ファイル、固定したソース、ライセンス、ビルド手順と機能試験を同梱しています。Apple Silicon公式版がある場合はその配布ページへリンクしています。

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/platform-tools-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/SHA256SUMS) · [CPU evidence](projects.json)

### Kubernetes・コンテナ

| ツールと上流バージョン | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [kompose v1.39.0](https://github.com/kubernetes/kompose/releases/tag/v1.39.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kompose-windows-arm64.zip) | [公式](https://github.com/kubernetes/kompose/releases/tag/v1.39.0) | Compose設定をDeploymentとServiceに変換 |
| [kind v0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kind-windows-arm64.zip) | [公式](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) | 模擬Docker CLIの一覧から重複のないクラスタ名を取得 |
| [krew v0.5.0](https://github.com/kubernetes-sigs/krew/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/krew-windows-arm64.zip) | [公式](https://github.com/kubernetes-sigs/krew/releases/tag/v0.5.0) | ローカルの登録情報からプラグイン一覧を表示 |
| [kubectl-tree v0.6.0](https://github.com/ahmetb/kubectl-tree/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubectl-tree-windows-arm64.zip) | [公式](https://github.com/ahmetb/kubectl-tree/releases/tag/v0.6.0) | ローカルの模擬Kubernetes APIでPodの親子関係を表示 |
| [kubectl-foreach v0.3.0](https://github.com/ahmetb/kubectl-foreach/releases/tag/v0.3.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubectl-foreach-windows-arm64.zip) | [公式](https://github.com/ahmetb/kubectl-foreach/releases/tag/v0.3.0) | 模擬kubectlでコンテキストの選択とコマンド引き渡しを検証 |
| [kubeval v0.16.1](https://github.com/instrumenta/kubeval/releases/tag/v0.16.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeval-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeval-macos-arm64.zip) | ローカルスキーマでマニフェストの合格と不合格を確認 |
| [kubeseal v0.41.2](https://github.com/bitnami/sealed-secrets/releases/tag/v0.41.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/kubeseal-windows-arm64.zip) | [公式](https://github.com/bitnami/sealed-secrets/releases/tag/v0.41.2) | 試験用の証明書と鍵でSecretを暗号化・復元 |
| [polaris v10.2.7](https://github.com/FairwindsOps/polaris/releases/tag/v10.2.7) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/polaris-windows-arm64.zip) | [公式](https://github.com/FairwindsOps/polaris/releases/tag/v10.2.7) | Pod定義を監査してJSONレポートを確認 |
| [helm-unittest v1.3.0](https://github.com/helm-unittest/helm-unittest/releases/tag/v1.3.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/helm-unittest-windows-arm64.zip) | [公式](https://github.com/helm-unittest/helm-unittest/releases/tag/v1.3.0) | ローカルのHelmチャートを描画してリソース名をテスト |
| [container-structure-test v1.22.1](https://github.com/GoogleContainerTools/container-structure-test/releases/tag/v1.22.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/container-structure-test-windows-arm64.zip) | [公式](https://github.com/GoogleContainerTools/container-structure-test/releases/tag/v1.22.1) | hostドライバーとローカルメタデータを使ってファイル内容を検査 |
| [tk v0.40.2](https://github.com/grafana/tanka/releases/tag/v0.40.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tk-windows-arm64.zip) | [公式](https://github.com/grafana/tanka/releases/tag/v0.40.2) | Grafana TankaでJsonnet式を整形 |
| [jb v0.6.0](https://github.com/jsonnet-bundler/jsonnet-bundler/releases/tag/v0.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/jb-windows-arm64.zip) | [公式](https://github.com/jsonnet-bundler/jsonnet-bundler/releases/tag/v0.6.0) | Jsonnet依存マニフェストを初期化 |

### データベース・地理情報

| ツールと上流バージョン | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [dbmate v2.38.2](https://github.com/amacneil/dbmate/releases/tag/v2.38.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/dbmate-windows-arm64.zip) | [公式](https://github.com/amacneil/dbmate/releases/tag/v2.38.2) | SQLiteマイグレーションを実行してテーブルを確認 |
| [tbls v1.97.0](https://github.com/k1LoW/tbls/releases/tag/v1.97.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tbls-windows-arm64.zip) | [公式](https://github.com/k1LoW/tbls/releases/tag/v1.97.0) | SQLiteのスキーマからテーブルを列挙 |
| [trdsql v1.2.3](https://github.com/noborus/trdsql/releases/tag/v1.2.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/trdsql-windows-arm64.zip) | [公式](https://github.com/noborus/trdsql/releases/tag/v1.2.3) | SQLでCSVの列を集計 |
| [tile38-server 1.38.0](https://github.com/tidwall/tile38/releases/tag/1.38.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tile38-server-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/tile38-server-macos-arm64.zip) | 起動したTile38サーバーに座標を登録して取得 |

### 開発・テスト

| ツールと上流バージョン | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [devd v0.9](https://github.com/cortesi/devd/releases/tag/v0.9) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/devd-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/devd-macos-arm64.zip) | HTTPで配信したテキストの内容を照合 |
| [modd v0.8](https://github.com/cortesi/modd/releases/tag/v0.8) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/modd-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/modd-macos-arm64.zip) | 内蔵シェルでコマンドを実行 |
| [pt v2.2.0](https://github.com/monochromegane/the_platinum_searcher/releases/tag/v2.2.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pt-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pt-macos-arm64.zip) | Platinum Searcherでディレクトリ内のテキストを検索 |
| [grpcui v1.5.4](https://github.com/fullstorydev/grpcui/releases/tag/v1.5.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/grpcui-windows-arm64.zip) | [公式](https://github.com/fullstorydev/grpcui/releases/tag/v1.5.4) | ローカルのproto定義とHTTP/2接続からWeb UIを生成 |
| [runn v1.11.2](https://github.com/k1LoW/runn/releases/tag/v1.11.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/runn-windows-arm64.zip) | [公式](https://github.com/k1LoW/runn/releases/tag/v1.11.2) | ランブックの式を実行してJSON結果を確認 |
| [gotestfmt v2.5.0](https://github.com/GoTestTools/gotestfmt/releases/tag/v2.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/gotestfmt-windows-arm64.zip) | [公式](https://github.com/GoTestTools/gotestfmt/releases/tag/v2.5.0) | 実際のGoテスト出力をGitHub Actions用に整形 |
| [soft v0.12.4](https://github.com/charmbracelet/soft-serve/releases/tag/v0.12.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/soft-windows-arm64.zip) | [公式](https://github.com/charmbracelet/soft-serve/releases/tag/v0.12.4) | Soft ServeのDBを初期化してSQLiteスキーマを確認 |
| [chamber v3.1.5](https://github.com/segmentio/chamber/releases/tag/v3.1.5) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/chamber-windows-arm64.zip) | [公式](https://github.com/segmentio/chamber/releases/tag/v3.1.5) | 外部ストアに接続せずnullバックエンド経由で子プロセスを実行 |

### 文書・画像・端末ツール

| ツールと上流バージョン | Windows ARM64 | macOS ARM64 | 機能試験 |
| --- | --- | --- | --- |
| [pup v0.4.0](https://github.com/ericchiang/pup/releases/tag/v0.4.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pup-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pup-macos-arm64.zip) | CSSセレクターでHTML要素のテキストを抽出 |
| [triangle v2.0.0](https://github.com/esimov/triangle/releases/tag/v2.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/triangle-windows-arm64.zip) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/triangle-macos-arm64.zip) | PNGから三角形で構成したSVGを生成 |
| [s v0.8.1](https://github.com/zquestz/s/releases/tag/v0.8.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/s-windows-arm64.zip) | [公式](https://github.com/zquestz/s/releases/tag/v0.8.1) | ブラウザーを開かず検索URLを生成 |
| [melt v0.6.2](https://github.com/charmbracelet/melt/releases/tag/v0.6.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/melt-windows-arm64.zip) | [公式](https://github.com/charmbracelet/melt/releases/tag/v0.6.2) | 上流の試験鍵でニーモニックを照合し、ビルド時に復元を検証 |
| [pop v0.5.0](https://github.com/charmbracelet/pop/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/pop-windows-arm64.zip) | [公式](https://github.com/charmbracelet/pop/releases/tag/v0.5.0) | ローカルの試験用SMTPサーバーでメールを受信 |
| [deck v1.24.5](https://github.com/k1LoW/deck/releases/tag/v1.24.5) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/platform-tools-arm64-2026.12.1/deck-windows-arm64.zip) | [公式](https://github.com/k1LoW/deck/releases/tag/v1.24.5) | ビルド時にMarkdown解析を試験し、CLIで認証情報の不足を診断 |

### ビルドと試験

カタログのルートで、ARM64ネイティブのGo 1.27.4、Git、Python 3.11以上を使用します。WindowsのdbmateとtblsはSQLite用にllvm-mingwの20261117版（ARM64、UCRT）が必要です。そのbinディレクトリをPATHに追加してください。ZIPのrecipe内では同梱のbuild.pyをcatalogオプションなしで実行できます。一部の試験はGo、Git、OpenSSL、OpenSSHも使用します。各ツールの試験範囲は上表のとおりです。

```sh
python go-tools/build.py --catalog platform-tools PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```
