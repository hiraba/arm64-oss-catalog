#!/usr/bin/env bash
# Compile the three page-relocation handlers tested in the separate COFF experiment.
set -euo pipefail
archive="$stage/ghc-coff-source.tar.gz"
patch_file="$stage/ghc-page-relocations.patch"
curl -fsSL --retry 3 https://codeload.github.com/ghc/ghc/tar.gz/9033629ce22a4688976e97143a50ff0c7e5a9653 -o "$archive"
curl -fsSL --retry 3 https://raw.githubusercontent.com/hiraba/arm64-oss-catalog/8cb2be95d46e5e395e69c926fc18d43d7b323923/ports/pandoc/coff/ghc-page-relocations.patch -o "$patch_file"
echo "0d44c01e44833c0d16618cdbc36ea8d5db98727b79da9da886436a0ed426df76  $archive" | sha256sum -c -
echo "09b36b514caf320b1ef29d8cfdfdb3bf8ff25278a75145573702ccce5807c0c8  $patch_file" | sha256sum -c -
ghc_source="$stage/ghc-coff"
mkdir "$ghc_source"
tar -xf "$archive" -C "$ghc_source" --strip-components=1
patch -d "$ghc_source" -p1 < "$patch_file"
rts_include=$(dirname "$(find "$stage/install" -name Rts.h -print -quit)")
"$CC" -O2 -I"$rts_include" -I"$ghc_source/utils/fs" -I"$ghc_source/rts" -I"$ghc_source/rts/include" \
    -c "$ghc_source/rts/linker/PEi386.c" -o "$stage/test/page-fix.obj"
