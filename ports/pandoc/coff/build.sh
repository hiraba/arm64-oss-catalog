#!/usr/bin/env bash
set -euo pipefail
recipe=$(cd "$(dirname "$0")" && pwd)
source "$recipe/../cross-env.sh"
src="$stage/ghc-source"
mkdir -p "$src"
curl -fsSL --retry 3 https://codeload.github.com/ghc/ghc/tar.gz/9033629ce22a4688976e97143a50ff0c7e5a9653 -o "$stage/source.tar.gz"
echo "0d44c01e44833c0d16618cdbc36ea8d5db98727b79da9da886436a0ed426df76  $stage/source.tar.gz" | sha256sum -c -
tar xzf "$stage/source.tar.gz" -C "$src" --strip-components=1
patch -d "$src" -p1 < "$recipe/ghc-page-relocations.patch"
cd "$stage/test"
ghc=aarch64-unknown-mingw32-ghc
rts_inc=$("$ghc" --print-libdir)/include
if [[ ! -f "$rts_inc/Rts.h" ]]; then
  rts_inc=$(dirname "$(find "$stage/install" -name Rts.h -print -quit)")
fi
"$CC" -O2 -I"$rts_inc" -I"$src/utils/fs" -I"$src/rts" -I"$src/rts/include" \
    -c "$src/rts/linker/PEi386.c" -o page-fix.obj
out="$GITHUB_WORKSPACE/coff-result"
mkdir -p "$out"
"$CC" -O1 -c "$recipe/resources.c" -o "$out/resources.obj"
"$OBJDUMP" -r "$out/resources.obj" | tee record.txt
for reloc in PAGEBASE_REL21 PAGEOFFSET_12A PAGEOFFSET_12L; do grep -q "$reloc" record.txt; done
"$ghc" -package ghci "-optl-fuse-ld=$prefix-ld" -optl--rtlib=compiler-rt \
    -outputdir "$stage/test" "$recipe/Check.hs" page-fix.obj -o "$out/check.exe"
