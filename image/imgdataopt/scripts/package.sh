#!/bin/sh
# Build both archives from the same committed source, including that source in each.
set -eu
cd "$(dirname "$0")/.."
root=$PWD
revision=$(git rev-parse HEAD)
prefix=$(git rev-parse --show-prefix)
tree=$revision
if [ -n "$prefix" ]; then tree="$revision:${prefix%/}"; fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/src" "$stage/packages"
git -C "$(git rev-parse --show-toplevel)" archive --format=tar.gz --prefix=imgdataopt/ -o "$stage/source.tar.gz" "$tree"
tar -xzf "$stage/source.tar.gz" -C "$stage/src" --strip-components 1
cd "$stage/src"
version=$(awk -F'"' '/^#define IMGDATAOPT_PORT_VERSION / {print $2}' version.h)
make -j2 macos-arm64 windows-arm64
test "$(lipo -archs dist/macos-arm64/imgdataopt)" = arm64
codesign --verify --strict dist/macos-arm64/imgdataopt
python3 - <<'PY'
from pathlib import Path
import struct
exe = Path("dist/windows-arm64/imgdataopt.exe").read_bytes()
pe = struct.unpack_from("<I", exe, 0x3c)[0]
if exe[:2] != b"MZ" or exe[pe:pe+6] != b"PE\0\0\x64\xaa":
    raise SystemExit("Expected a Windows ARM64 executable")
PY
bash png_test/png_test.sh "$PWD/dist/macos-arm64/imgdataopt" > "$stage/png-test.log" 2>&1 || {
    tail -30 "$stage/png-test.log" >&2
    exit 1
}
python3 tests/verify.py dist/macos-arm64/imgdataopt
for platform in macos-arm64 windows-arm64; do
    name=imgdataopt-$version-$platform
    bundle=$stage/$name
    mkdir "$bundle"
    cp dist/"$platform"/* LICENSE README.md README.txt ARM64.md NOTICE.md "$bundle/"
    mkdir "$bundle/licenses"
    cp vendor/zlib/LICENSE "$bundle/licenses/zlib.txt"
    if [ "$platform" = windows-arm64 ]; then cp licenses/*.txt "$bundle/licenses/"; fi
    cp "$stage/source.tar.gz" "$bundle/source.tar.gz"
    cp png_test/hello.rgb8.ppm "$bundle/example.ppm"
    printf '%s\n' "$revision" > "$bundle/SOURCE_COMMIT"
    (cd "$stage" && zip -q -r "packages/$name.zip" "$name")
done
(cd "$stage/packages" && shasum -a 256 *.zip > SHA256SUMS)
mkdir -p "$root/release/$version"
cp "$stage/packages/"* "$root/release/$version/"
