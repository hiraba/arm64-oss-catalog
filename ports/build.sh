#!/usr/bin/env bash
# Build one pinned project in an isolated directory on a native ARM64 host.
set -euo pipefail
project=${1:?project path}
out=${2:?empty output directory}
mkdir -p "$out"
out=$(cd "$out" && pwd)
test -z "$(ls -A "$out")"
root=$(cd "$(dirname "$0")/.." && pwd)
module="$root/$project"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/source"
git -C "$module" archive HEAD | tar -x -C "$work/source"
cd "$work/source"
name=${project##*/}
suffix=
if [[ ${MSYSTEM:-} == CLANGARM64 ]]; then suffix=.exe; fi
export CC=clang CXX=clang++
export CMAKE_BUILD_PARALLEL_LEVEL=${CMAKE_BUILD_PARALLEL_LEVEL:-4}
build="$work/build"
configure() {
  cmake -G Ninja -S "${source_dir:-.}" -B "$build" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_INSTALL_PREFIX="$out" "$@"
}
case "$name" in
  ww2ogg)
    clang -O2 -c src/crc.c -o "$work/crc.o"
    clang++ -std=c++98 -O2 src/*.cpp "$work/crc.o" -o "$out/ww2ogg$suffix"
    cp packed_codebooks*.bin "$out/"
    ;;
  guetzli)
    clang++ -std=c++11 -O2 -I. -Ithird_party/butteraugli guetzli/*.cc \
      third_party/butteraugli/butteraugli/butteraugli.cc $(pkg-config --libs --cflags libpng) -o "$out/guetzli$suffix"
    ;;
  maxcso)
    patch -p1 < "$root/ports/maxcso/stdio.patch"
    source_dir="$root/ports/maxcso"
    configure -DUPSTREAM="$PWD"
    cmake --build "$build"
    cp "$build/maxcso$suffix" "$out/"
    ;;
  xlsxio)
    configure -DCMAKE_C_FLAGS=-DBUILD_XLSXIO_STATIC -DLIBZIP_DIR="$(pkg-config --variable=prefix libzip)" -DWITH_LIBZIP=ON -DBUILD_SHARED=OFF -DBUILD_EXAMPLES=OFF -DBUILD_DOCUMENTATION=OFF
    cmake --build "$build"
    cmake --install "$build"
    ;;
  binjgb)
    patch -p1 < "$root/ports/binjgb-algorithm.patch"
    git -C "$module/third_party/imgui" archive HEAD | tar -x -C third_party/imgui
    configure -DCMAKE_FIND_PACKAGE_PREFER_CONFIG=ON
    cmake --build "$build" --target binjgb binjgb-debugger binjgb-tester binjgb-tester-debug
    cmake --install "$build"
    ;;
  wabt)
    for dep in picosha2 wasm-c-api; do
      git -C "$module/third_party/$dep" archive HEAD | tar -x -C "third_party/$dep"
    done
    configure -DBUILD_TESTS=OFF -DBUILD_LIBWASM=OFF -DWITH_WASI=OFF
    cmake --build "$build"
    cmake --install "$build"
    ;;
  rfxgen)
    raylib=${RAYLIB_SOURCE:-"$work/raylib"}
    revision=c1ab645ca298a2801097931d1079b10ff7eb9df8
    if [[ ! -d "$raylib" ]]; then git clone -q --branch 5.5 --depth 1 https://github.com/raysan5/raylib "$raylib"; fi
    test "$(git -C "$raylib" rev-parse HEAD)" = "$revision"
    source_dir="$raylib"
    configure -DBUILD_EXAMPLES=OFF -DBUILD_SHARED_LIBS=OFF
    cmake --build "$build" --target raylib
    if [[ -n "$suffix" ]]; then
      libs=(-lopengl32 -lgdi32 -lwinmm -lcomdlg32 -lole32 -lshell32 -luuid)
    else
      libs=(-framework OpenGL -framework Cocoa -framework IOKit -framework CoreAudio -framework CoreVideo)
    fi
    clang -std=gnu99 -O2 -DPLATFORM_DESKTOP -Isrc/external -I"$raylib/src" src/rfxgen.c src/external/tinyfiledialogs.c \
      "$build/raylib/libraylib.a" "${libs[@]}" -o "$out/rfxgen$suffix"
    cp "$raylib/LICENSE" "$out/RAYLIB-LICENSE"
    ;;
  vgmstream)
    options=()
    if [[ ${VGM_CODECS:-core} == full ]]; then
      source "$root/ports/vgmstream/codecs.sh"
      options+=("-DCELT_ROOT=$celt_root")
    fi
    configure "${options[@]}" -DBUILD_V123=OFF -DBUILD_AUDACIOUS=OFF -DBUILD_WINAMP=OFF -DBUILD_XMPLAY=OFF \
      -DUSE_G719=ON -DUSE_CELT=OFF -DUSE_MPEG=OFF -DUSE_VORBIS=OFF -DUSE_FFMPEG=OFF -DUSE_SPEEX=OFF
    cmake --build "$build" --target vgmstream_cli
    cp "$build/cli/vgmstream-cli$suffix" "$out/"
    ;;
  xsv)
    if [[ -n "$suffix" || ${OS:-} == Windows_NT ]]; then cp "$root/ports/xsv/Cargo.lock" Cargo.lock; fi
    if [[ -n "$suffix" || ${OS:-} == Windows_NT ]]; then target=aarch64-pc-windows-msvc; suffix=.exe
    else target=aarch64-apple-darwin; fi
    cargo build --release --locked --target "$target" --target-dir "$build"
    cp "$build/$target/release/xsv$suffix" "$out/"
    ;;
  *) echo "Unknown port: $project" >&2; exit 2 ;;
esac
for file in COPYING LICENSE LICENSE.txt LICENSE.md LICENSE-MIT UNLICENSE; do
  if [[ -f "$file" ]]; then cp "$file" "$out/"; fi
done
git -C "$module" rev-parse HEAD > "$out/SOURCE_COMMIT"
