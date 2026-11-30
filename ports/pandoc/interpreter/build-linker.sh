#!/usr/bin/env bash
# Port the two PE/COFF linker files from Nithin Aashik's upstream GHC !16979.
# https://gitlab.haskell.org/ghc/ghc/-/merge_requests/16979
# base 19ff36f2aede0ca2e554016ff22c71e73aa9803b, head c1076df2591f272202ba82e8c807aea6f238fd63
set -euo pipefail
archive="$stage/ghc-coff-source.tar.gz"
patch_file="$src/upstream-coff.patch"
curl -fsSL --retry 3 https://codeload.github.com/ghc/ghc/tar.gz/9033629ce22a4688976e97143a50ff0c7e5a9653 -o "$archive"
echo "0d44c01e44833c0d16618cdbc36ea8d5db98727b79da9da886436a0ed426df76  $archive" | sha256sum -c -
echo "bcd68ef24db7c5135947fdeeeda957a84026dee9e46439a958b564b35c29e4b4  $patch_file" | sha256sum -c -
ghc_source="$stage/ghc-coff"
mkdir "$ghc_source"
tar -xf "$archive" -C "$ghc_source" --strip-components=1
patch -F 0 -d "$ghc_source" -p1 < "$patch_file"
rts_include=$(dirname "$(find "$stage/install" -name Rts.h -print -quit)")
"$CC" -O2 -I"$rts_include" -I"$ghc_source/utils/fs" -I"$ghc_source/rts" -I"$ghc_source/rts/include" \
    -c "$ghc_source/rts/linker/PEi386.c" -o "$stage/test/page-fix.obj"
