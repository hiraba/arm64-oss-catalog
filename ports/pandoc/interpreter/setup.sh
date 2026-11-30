#!/usr/bin/env bash
# Source after cross-env.sh; leave the verified Wine interpreter environment active.
src=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wine_pkg=wine-arm64ec-msys2-deb12.tar.xz
curl -fsSL --retry 3 "https://gitlab.haskell.org/api/v4/projects/3815/packages/generic/wine-arm64ec-msys2/10.7/$wine_pkg" -o "$wine_pkg"
echo "9e6fee682b496d1a667b0d2a58daac02cccca3efbf8fab1c9ec9ed031d623e1c  $wine_pkg" | sha256sum --check
tar -xf "$wine_pkg" -C "$stage"
export PANDOC_WINE="$stage/opt/wine-arm64ec-msys2-deb12/bin/wine"
export WINEPREFIX="$stage/wineprefix" WINEDEBUG=-all
export PANDOC_TARGET_ISERV="$stage/test/iserv.exe"
cd "$stage/test"
ghc=aarch64-unknown-mingw32-ghc
flags=("-optl-fuse-ld=$prefix-ld" -optl--rtlib=compiler-rt)
# Compile precisely these archive members into the interpreter image. GHC's
# Windows symbol lookup searches the process export table using GetProcAddress.
# The manifest lets the server acknowledge archives already present in that image.
export PANDOC_ISERV_ARCHIVES="$stage/test/prelinked.txt"
: > "$PANDOC_ISERV_ARCHIVES"
python3 "$src/import-libraries.py" "$stage/toolchain/aarch64-w64-mingw32/lib" "$PANDOC_ISERV_ARCHIVES.imports"
cp "$stage"/toolchain/aarch64-w64-mingw32/bin/*.dll "$stage/test/"
static=()
for package in template-haskell ghc-boot-th ghc-internal ghc-prim ghc-bignum base Win32 array bytestring deepseq directory filepath os-string time; do
  archive=$(find "$stage/install" -type f -name "libHS${package}-[0-9]*.a" | grep -Ev '(_p|_debug|_thr)\.a$' | head -1)
  test -n "$archive"
  static+=("$archive")
  printf '%s\n' "$archive" >> "$PANDOC_ISERV_ARCHIVES"
done
for runtime in mingw32 mingwex msvcrt ucrt; do
  archive="$stage/toolchain/aarch64-w64-mingw32/lib/lib$runtime.a"
  test -f "$archive" && printf '%s\n' "$archive" >> "$PANDOC_ISERV_ARCHIVES"
done
source "$src/build-linker.sh"
tables="$stage/test/symbols"
python3 "$src/register-symbols.py" "$NM" "$tables" "${static[@]}"
export CC rts_include
find "$tables" -name '*.c' -print0 | xargs -0 -P 4 -n 1 sh -c '"$CC" -O0 -I"$rts_include" -c "$1" -o "${1%.c}.obj"' sh
options=("$stage/test/page-fix.obj" "$tables"/*.obj "-optl-Wl,--whole-archive")
for archive in "${static[@]}"; do options+=("-optl$archive"); done
options+=("-optl-Wl,--no-whole-archive")
# GHC's utils/iserv/cbits/iservmain.c sets RtsConfig.keep_cafs because
# objects loaded later may refer to any statically linked Haskell CAF.
"$ghc" "${flags[@]}" -fkeep-cafs -rtsopts -with-rtsopts=--io-manager=win32-legacy -package ghci -package containers -package template-haskell -package directory -package filepath -package bytestring -package Win32 \
  "${options[@]}" "$src/Main.hs" -outputdir iserv-build -o iserv.exe
