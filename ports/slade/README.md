# SLADE 3.3.2 on ARM64

[日本語](#日本語)

On Windows, extract the archive to a writable directory and launch `SLADE.exe`. Keep `slade.pk3` next to the executable. The port uses the upstream editor, scripting and resource data. It corrects the architecture shown in About and crash reports, and updates the Windows application manifest for ARM64. The build uses the static ARM64 vcpkg triplet, Visual Studio 2026 and wxWidgets 3.3.4. [Build recipe and native test](https://github.com/hiraba/arm64-oss-catalog/blob/main/.github/workflows/slade-arm64.yml) · [Upstream source](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf)

A fresh Windows ARM64 runner downloaded the public ZIP, checked its SHA-256 and PE architecture, used the editor to rename and replace a WAD lump, saved and reopened the WAD, and independently checked the saved bytes. [Windows downloads and corresponding source](https://github.com/hiraba/arm64-oss-catalog/releases/tag/slade-3.3.2-arm64.1) · [Public ZIP test](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46452447972)

On Mac, install the upstream `SLADE_3.3.2_macos_arm64.dmg`. The SHA-256 is `25426dd48ce869394786be03aa6ead7817ef690c5564169c37df505170474371`. On Apple Silicon the editor initialized OpenGL 4.1, opened a generated one-lump PWAD, renamed the lump, replaced its data, saved a second WAD and reopened it. An independent WAD reader checked the saved lump name and payload. [Official Mac build](https://github.com/sirjuddington/SLADE/releases/tag/3.3.2)

The smoke test runs the editor in portable mode and waits for the generated PWAD path and editor initialization in its log. Run it against a writable copy of the application. The probe does not require commercial game data.

```sh
python3 ports/slade/archive-smoke.py /path/to/slade.app/Contents/MacOS/slade
```

## 日本語

Windowsではアーカイブを展開し、`slade.pk3` と同じフォルダーにある `SLADE.exe` を起動します。上流のエディター、スクリプト、素材データを使用し、バージョン情報とクラッシュレポートのCPU表示、およびWindowsのアプリマニフェストをARM64に対応させています。ビルド環境はVisual Studio 2026、vcpkgのARM64静的ライブラリ、wxWidgets 3.3.4です。[ビルドとネイティブテスト](https://github.com/hiraba/arm64-oss-catalog/blob/main/.github/workflows/slade-arm64.yml) · [上流ソース](https://github.com/sirjuddington/SLADE/tree/e08b4a7a0b6c08fd23f7559d2b8cea7a521e32cf)

新しいWindows ARM64環境で公開ZIPをダウンロードし、SHA-256とPEのCPUを確認しました。エディターでWADエントリーの名前と内容を変更して保存し、再度開きました。保存したバイト列の独立検証にも成功しました。[Windows版と対応ソース](https://github.com/hiraba/arm64-oss-catalog/releases/tag/slade-3.3.2-arm64.1) · [公開ZIPの検証結果](https://github.com/hiraba/arm64-oss-catalog/actions/runs/46452447972)

Macでは作者配布の `SLADE_3.3.2_macos_arm64.dmg` を使用します。上記のSHA-256を照合し、Apple SiliconでOpenGL 4.1の初期化を確認しました。テスト用の1エントリーのPWADを開き、エントリー名と内容を変更して別名保存し、再度開きました。保存結果の名前とデータは独立したWAD読み取り処理でも照合しました。[Mac公式版](https://github.com/sirjuddington/SLADE/releases/tag/3.3.2)

上記のテストは書き込み可能なアプリのコピーをポータブルモードで起動し、自動生成したPWADのパスと初期化完了のログを確認します。市販ゲームのデータは不要です。
