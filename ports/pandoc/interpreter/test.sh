#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
source "$src/../cross-env.sh"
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
for package in template-haskell ghc-boot-th ghc-internal ghc-prim ghc-bignum base; do
  archive=$(find "$stage/install" -type f -name "libHS${package}-[0-9]*.a" | grep -Ev '(_p|_debug|_thr)\.a$' | head -1)
  test -n "$archive"
  static+=("$archive")
  printf '%s\n' "$archive" >> "$PANDOC_ISERV_ARCHIVES"
done
for runtime in mingw32 mingwex msvcrt ucrt; do
  archive="$stage/toolchain/aarch64-w64-mingw32/lib/lib$runtime.a"
  test -f "$archive" && printf '%s\n' "$archive" >> "$PANDOC_ISERV_ARCHIVES"
done
python3 "$src/export-closures.py" "$NM" "$stage/test/iserv.def" "${static[@]}"
options=("-optl$stage/test/iserv.def" "-optl-Wl,--whole-archive")
for archive in "${static[@]}"; do options+=("-optl$archive"); done
options+=("-optl-Wl,--no-whole-archive")
"$ghc" "${flags[@]}" -package ghci -package containers -package template-haskell \
  "${options[@]}" "$src/Main.hs" -outputdir iserv-build -o iserv.exe
printf '%s\n' 'main = putStrLn "running native Windows ARM64 GHC output"' > Plain.hs
"$ghc" "${flags[@]}" Plain.hs -o plain.exe
"$PANDOC_WINE" plain.exe
cat > Splice.hs <<'HS'
{-# LANGUAGE TemplateHaskell #-}
module Main where
import Language.Haskell.TH (stringE, runIO)
main :: IO ()
main = putStrLn $(stringE =<< runIO (readFile "document-resource.txt"))
HS
echo -n 'Pandoc cross compiler evaluated a real IO splice' > document-resource.txt
"$ghc" "${flags[@]}" -v -fexternal-interpreter -pgmi "$src/wine-iserv.py" \
  -fprefer-byte-code -fbyte-code-and-object-code Splice.hs -o splice.exe
"$PANDOC_WINE" splice.exe | tr -d '\r' | grep -Fx 'Pandoc cross compiler evaluated a real IO splice'
