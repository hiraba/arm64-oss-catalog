# imgdataopt for ARM64

Convert opaque PNG and binary Netpbm images on Apple Silicon and Windows on Arm. imgdataopt looks for a smaller palette or bit depth while preserving the image dimensions and the colors of supported opaque inputs. It is a command-line tool originally written by Péter Szabó for pdfsizeopt. This fork adds native ARM64 builds and Windows Unicode filename support. [Upstream project](https://github.com/pts/imgdataopt) · [日本語の手順](ARM64.md)

## Try the release candidate

Extract the ZIP for your platform. From the extracted directory, convert the included sample and inspect the result.

| Platform | Command |
| --- | --- |
| Apple Silicon, macOS 11 or later | `./imgdataopt example.ppm example.png` |
| Windows 11 on Arm, PowerShell | `.\imgdataopt.exe example.ppm example.png` |

Run the executable with `--help` for usage or `--version` to identify the port. The Mac build has a local ad-hoc signature. The Windows build has no Authenticode signature. Each ZIP includes its corresponding source in `source.tar.gz` and the Git revision in `SOURCE_COMMIT`. The release directory contains SHA-256 checksums for both ZIPs.

## Image support

Use lowercase output extensions such as `.png`, `.ppm`, `.pgm`, and `.pbm`. The tool accepts non-interlaced grayscale, indexed and RGB PNGs up to 8 bits per channel and binary P4/P5/P6 inputs in the format described in the upstream README. Alpha-channel and 16-bit PNGs are unsupported. Palette transparency, color profiles and other metadata are discarded. Some damaged image streams are recovered with warnings for pdfsizeopt compatibility. Use a separate output file when converting original images. [Upstream format and option details](README.txt)

## Build and test

From the source directory on macOS, with Xcode Command Line Tools and Python 3.8 or later:

```sh
make macos-arm64
python3 tests/verify.py dist/macos-arm64/imgdataopt
bash png_test/png_test.sh "$PWD/dist/macos-arm64/imgdataopt"
```

To cross-build the Windows executable on macOS, add the macOS UCRT LLVM-MinGW toolchain's `bin` directory to your PATH and run `make windows-arm64`. On Windows 11 on Arm run `python tests/verify.py dist/windows-arm64/imgdataopt.exe` from the source directory. The test checks all 40 upstream PNG fixtures against the author's Intel output, exercises a Unicode filename round trip, and checks CLI failure behavior. [LLVM-MinGW build used for this port](https://github.com/mstorsjo/llvm-mingw/releases/tag/20261117)

## Prepare release archives

From a Git checkout on an Apple Silicon Mac with both toolchains available, run `./scripts/package.sh`. It builds the committed HEAD in a temporary directory, verifies both architecture headers and runs the Mac tests. It writes both ZIPs and `SHA256SUMS` under `release/<version>/`. From that directory verify the downloads with `shasum -a 256 -c SHA256SUMS`. The GitHub Actions workflow also runs the packaged Windows executable on a Windows ARM64 runner and checks it against the same reference outputs.

## License and provenance

The application is licensed under GPL-2.0-or-later. The ARM64 targets build the included zlib 1.4 sources. Historical targets and their original zlib sources are retained for upstream build compatibility. [License](LICENSE) · [Upstream revisions and third-party notices](NOTICE.md)
