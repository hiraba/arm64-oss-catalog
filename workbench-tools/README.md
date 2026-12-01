# Windows ARM64 workbench tools

[日本語](#日本語)

Native Windows ARM64 builds of 30 open-source projects. The 46 Windows downloads in their upstream releases listed below contained only x86 or x86-64 executables when checked on December 1, 2026. The manifest records each filename, SHA-256, PE machine type and pinned source commit.

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/workbench-tools-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/SHA256SUMS) · [CPU evidence](projects.json)

Compare the ZIP digest with SHA256SUMS, extract the ZIP, and run the executable. Each ZIP includes the upstream source archive, linked dependency sources, license notices, build recipe and test. Checks that need a server use temporary local fixtures.

### Files, documents and data

| Project and upstream release | Windows ARM64 | Tested operation |
| --- | --- | --- |
| [pdfcpu v0.16.4](https://github.com/pdfcpu/pdfcpu/releases/tag/v0.16.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pdfcpu-windows-arm64.zip) | Validate a PDF, merge it twice and verify the two-page result |
| [f2 v2.2.2](https://github.com/ayoisaiah/f2/releases/tag/v2.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/f2-windows-arm64.zip) | Rename a file with a pattern and compare its contents |
| [xq v1.5.1](https://github.com/sibprogrammer/xq/releases/tag/v1.5.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/xq-windows-arm64.zip) | Extract a city name from XML with XPath |
| [ls-lint v2.3.2](https://github.com/loeffel-io/ls-lint/releases/tag/v2.3.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ls-lint-windows-arm64.zip) | Detect a file name that violates a snake_case rule |
| [cfv v3.0.0](https://github.com/Boeing/config-file-validator/releases/tag/v3.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/cfv-windows-arm64.zip) | Format and validate JSON, then reject broken syntax |
| [cheat 5.1.0](https://github.com/cheat/cheat/releases/tag/5.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/cheat-windows-arm64.zip) | Load a named cheatsheet from a temporary directory |
| [pgroll v0.16.3](https://github.com/xataio/pgroll/releases/tag/v0.16.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pgroll-windows-arm64.zip) | Translate a SQL CREATE TABLE into a migration |
| [pgstream v1.6.0](https://github.com/xataio/pgstream/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pgstream-windows-arm64.zip) | Test the masking transformer and generate PowerShell completions |

### Git and development tools

| Project and upstream release | Windows ARM64 | Tested operation |
| --- | --- | --- |
| [git-sizer v1.6.0](https://github.com/github/git-sizer/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/git-sizer-windows-arm64.zip) | Measure a temporary Git repository and inspect its JSON metrics |
| [gitomatic v0.2](https://github.com/muesli/gitomatic/releases/tag/v0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/gitomatic-windows-arm64.zip) | Automatically commit a new file in a local repository |
| [mob 5.4.4](https://github.com/remotemobprogramming/mob/releases/tag/5.4.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/mob-windows-arm64.zip) | Read an overridden Git handover setting |
| [pack v0.40.11](https://github.com/buildpacks/pack/releases/tag/v0.40.11) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pack-windows-arm64.zip) | Write and read a local image pull policy |
| [tflint v0.66.0](https://github.com/terraform-linters/tflint/releases/tag/v0.66.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/tflint-windows-arm64.zip) | Lint a Terraform module and inspect the JSON report |
| [tfswitch v1.20.0](https://github.com/warrensbox/terraform-switcher/releases/tag/v1.20.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/tfswitch-windows-arm64.zip) | Resolve the Terraform version from a project file |
| [rain v1.24.4](https://github.com/aws-cloudformation/rain/releases/tag/v1.24.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/rain-windows-arm64.zip) | Convert a CloudFormation YAML template to JSON |

### Kubernetes and policy

| Project and upstream release | Windows ARM64 | Tested operation |
| --- | --- | --- |
| [aws-iam-authenticator v0.7.24](https://github.com/kubernetes-sigs/aws-iam-authenticator/releases/tag/v0.7.24) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/aws-iam-authenticator-windows-arm64.zip) | Generate a local webhook kubeconfig with a certificate authority |
| [velero v1.19.0](https://github.com/velero-io/velero/releases/tag/v1.19.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/velero-windows-arm64.zip) | Set and read the client backup namespace |
| [kapp v0.66.2](https://github.com/carvel-dev/kapp/releases/tag/v0.66.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/kapp-windows-arm64.zip) | Render the default Kubernetes deployment configuration |
| [kubent 0.7.3](https://github.com/doitintl/kube-no-trouble/releases/tag/0.7.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/kubent-windows-arm64.zip) | Detect a deprecated Ingress API in a local manifest |
| [opa v1.23.0](https://github.com/open-policy-agent/opa/releases/tag/v1.23.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/opa-windows-arm64.zip) | Evaluate a Rego expression and verify its numeric result |
| [datree 1.9.19](https://github.com/datreeio/datree/releases/tag/1.9.19) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/datree-windows-arm64.zip) | Round-trip a dummy token through local configuration |
| [ctop v0.7.7](https://github.com/bcicen/ctop/releases/tag/v0.7.7) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ctop-windows-arm64.zip) | Test terminal line wrapping and diagnose an invalid sort field |

### Networking and notifications

| Project and upstream release | Windows ARM64 | Tested operation |
| --- | --- | --- |
| [coredns v1.15.0](https://github.com/coredns/coredns/releases/tag/v1.15.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/coredns-windows-arm64.zip) | Serve a hosts record on loopback and verify the DNS wire response |
| [certstrap v1.4.1](https://github.com/square/certstrap/releases/tag/v1.4.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/certstrap-windows-arm64.zip) | Create a temporary certificate authority |
| [certigo v1.18.2](https://github.com/square/certigo/releases/tag/v1.18.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/certigo-windows-arm64.zip) | Read the subject of a generated X.509 certificate |
| [ethr v1.0.0](https://github.com/microsoft/ethr/releases/tag/v1.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ethr-windows-arm64.zip) | Run a short TCP latency probe against a loopback listener |
| [geoipupdate v8.0.0](https://github.com/maxmind/geoipupdate/releases/tag/v8.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/geoipupdate-windows-arm64.zip) | Exercise the config parser and detect an invalid account ID |
| [ghz v0.121.0](https://github.com/bojand/ghz/releases/tag/v0.121.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ghz-windows-arm64.zip) | Test gRPC method parsing and reject an unknown method in a local proto |
| [gotify-cli v2.4.0](https://github.com/gotify/cli/releases/tag/v2.4.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/gotify-cli-windows-arm64.zip) | Send a notification to a loopback HTTP receiver and inspect its body |
| [wuzz v0.5.0](https://github.com/asciimoo/wuzz/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/wuzz-windows-arm64.zip) | Test the upstream response formatter and display request key bindings |

### Build and test

Use Go 1.27.4, Git and Python 3.11 or later on Windows ARM64. The pgroll SQL parser also requires the ARM64 llvm-mingw UCRT toolchain (20261117) on PATH. The certigo test uses OpenSSL. From the catalog root, substitute the tool ID and extracted ZIP directory below.

```sh
python go-tools/build.py --catalog workbench-tools PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```

## 日本語

30件のOSSのWindows ARM64版です。2026年12月1日に下記の上流リリースのWindows配布物46個を展開したところ、実行ファイルはすべてx86またはx86-64でした。ファイル名、SHA-256、PEヘッダーのCPU型、ビルド元のコミットをマニフェストに記録しています。

[GitHub Release](https://github.com/hiraba/arm64-oss-catalog/releases/tag/workbench-tools-arm64-2026.12.1) · [SHA256SUMS](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/SHA256SUMS) · [CPU evidence](projects.json)

ZIPのハッシュをSHA256SUMSと照合して展開し、実行ファイルを起動してください。各ZIPには上流ソース、リンクした依存関係のソース、ライセンス、ビルド手順、試験コードを同梱しています。サーバーが必要な試験は一時的なローカル環境で実行します。

### ファイル・文書・データ

| プロジェクト・上流リリース | Windows ARM64 | 試験内容 |
| --- | --- | --- |
| [pdfcpu v0.16.4](https://github.com/pdfcpu/pdfcpu/releases/tag/v0.16.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pdfcpu-windows-arm64.zip) | PDFを検証し、同じ文書を結合して2ページになったことを確認 |
| [f2 v2.2.2](https://github.com/ayoisaiah/f2/releases/tag/v2.2.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/f2-windows-arm64.zip) | パターンでファイルを改名し内容を照合 |
| [xq v1.5.1](https://github.com/sibprogrammer/xq/releases/tag/v1.5.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/xq-windows-arm64.zip) | XPathでXMLから都市名を抽出 |
| [ls-lint v2.3.2](https://github.com/loeffel-io/ls-lint/releases/tag/v2.3.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ls-lint-windows-arm64.zip) | snake_case規則に違反したファイル名を検出 |
| [cfv v3.0.0](https://github.com/Boeing/config-file-validator/releases/tag/v3.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/cfv-windows-arm64.zip) | JSONを整形・検証し、構文エラーを検出 |
| [cheat 5.1.0](https://github.com/cheat/cheat/releases/tag/5.1.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/cheat-windows-arm64.zip) | 一時ディレクトリから指定したチートシートを表示 |
| [pgroll v0.16.3](https://github.com/xataio/pgroll/releases/tag/v0.16.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pgroll-windows-arm64.zip) | SQLのCREATE TABLEをマイグレーションに変換 |
| [pgstream v1.6.0](https://github.com/xataio/pgstream/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pgstream-windows-arm64.zip) | マスク変換を単体試験し、PowerShell補完を生成 |

### Git・開発

| プロジェクト・上流リリース | Windows ARM64 | 試験内容 |
| --- | --- | --- |
| [git-sizer v1.6.0](https://github.com/github/git-sizer/releases/tag/v1.6.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/git-sizer-windows-arm64.zip) | 一時Gitリポジトリを計測しJSON指標を確認 |
| [gitomatic v0.2](https://github.com/muesli/gitomatic/releases/tag/v0.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/gitomatic-windows-arm64.zip) | ローカルリポジトリへの新規ファイルの自動コミットを確認 |
| [mob 5.4.4](https://github.com/remotemobprogramming/mob/releases/tag/5.4.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/mob-windows-arm64.zip) | Git引き継ぎ設定の上書き値を確認 |
| [pack v0.40.11](https://github.com/buildpacks/pack/releases/tag/v0.40.11) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/pack-windows-arm64.zip) | コンテナイメージの取得ポリシーを設定して再読込 |
| [tflint v0.66.0](https://github.com/terraform-linters/tflint/releases/tag/v0.66.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/tflint-windows-arm64.zip) | Terraformモジュールを検査しJSONレポートを確認 |
| [tfswitch v1.20.0](https://github.com/warrensbox/terraform-switcher/releases/tag/v1.20.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/tfswitch-windows-arm64.zip) | プロジェクトファイルからTerraformバージョンを解決 |
| [rain v1.24.4](https://github.com/aws-cloudformation/rain/releases/tag/v1.24.4) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/rain-windows-arm64.zip) | CloudFormationテンプレートをYAMLからJSONへ変換 |

### Kubernetes・ポリシー

| プロジェクト・上流リリース | Windows ARM64 | 試験内容 |
| --- | --- | --- |
| [aws-iam-authenticator v0.7.24](https://github.com/kubernetes-sigs/aws-iam-authenticator/releases/tag/v0.7.24) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/aws-iam-authenticator-windows-arm64.zip) | 認証局を含むwebhook用kubeconfigをローカル生成 |
| [velero v1.19.0](https://github.com/velero-io/velero/releases/tag/v1.19.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/velero-windows-arm64.zip) | バックアップ先のクライアント名前空間を設定・再読込 |
| [kapp v0.66.2](https://github.com/carvel-dev/kapp/releases/tag/v0.66.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/kapp-windows-arm64.zip) | Kubernetesの既定デプロイ設定を出力 |
| [kubent 0.7.3](https://github.com/doitintl/kube-no-trouble/releases/tag/0.7.3) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/kubent-windows-arm64.zip) | マニフェスト内の廃止済みIngress APIを検出 |
| [opa v1.23.0](https://github.com/open-policy-agent/opa/releases/tag/v1.23.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/opa-windows-arm64.zip) | Rego式を評価して数値結果を照合 |
| [datree 1.9.19](https://github.com/datreeio/datree/releases/tag/1.9.19) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/datree-windows-arm64.zip) | 試験用トークンをローカル設定に保存し再読込 |
| [ctop v0.7.7](https://github.com/bcicen/ctop/releases/tag/v0.7.7) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ctop-windows-arm64.zip) | 端末の行折り返しを単体試験し、不正なソート項目を検出 |

### 通信・通知

| プロジェクト・上流リリース | Windows ARM64 | 試験内容 |
| --- | --- | --- |
| [coredns v1.15.0](https://github.com/coredns/coredns/releases/tag/v1.15.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/coredns-windows-arm64.zip) | ローカルでhostsレコードを配信しDNS応答のIPアドレスを照合 |
| [certstrap v1.4.1](https://github.com/square/certstrap/releases/tag/v1.4.1) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/certstrap-windows-arm64.zip) | 試験用の認証局を生成 |
| [certigo v1.18.2](https://github.com/square/certigo/releases/tag/v1.18.2) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/certigo-windows-arm64.zip) | 生成したX.509証明書のサブジェクトを確認 |
| [ethr v1.0.0](https://github.com/microsoft/ethr/releases/tag/v1.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ethr-windows-arm64.zip) | ループバックの接続先でTCP遅延を計測 |
| [geoipupdate v8.0.0](https://github.com/maxmind/geoipupdate/releases/tag/v8.0.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/geoipupdate-windows-arm64.zip) | 設定パーサーを試験し、不正なアカウントIDを検出 |
| [ghz v0.121.0](https://github.com/bojand/ghz/releases/tag/v0.121.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/ghz-windows-arm64.zip) | gRPCメソッド名の解析を試験し、protoに存在しないメソッドを検出 |
| [gotify-cli v2.4.0](https://github.com/gotify/cli/releases/tag/v2.4.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/gotify-cli-windows-arm64.zip) | ローカルHTTP受信先へ通知を送り本文を照合 |
| [wuzz v0.5.0](https://github.com/asciimoo/wuzz/releases/tag/v0.5.0) | [ZIP](https://github.com/hiraba/arm64-oss-catalog/releases/download/workbench-tools-arm64-2026.12.1/wuzz-windows-arm64.zip) | 応答整形を単体試験し、リクエスト操作のキーバインドを表示 |

### ビルドと試験

Windows ARM64でGo 1.27.4、Git、Python 3.11以上を使用します。pgrollのSQLパーサーはARM64版llvm-mingw UCRT（20261117）をPATH上に必要とします。certigoの試験にはOpenSSLを使用します。カタログのルートで下記のIDと展開先を置き換えて実行してください。

```sh
python go-tools/build.py --catalog workbench-tools PROJECT dist
python UNPACKED/recipe/check.py PROJECT UNPACKED
```
