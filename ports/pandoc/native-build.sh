#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")" && pwd)
source "$repo/cross-env.sh"
# crypton-x509-system names Crypt32 with Windows casing. Linux resolves
# import archives case-sensitively, so expose the original LLVM MinGW file
# with the package's spelling before discovering import libraries for GHCi.
target_lib="$stage/toolchain/aarch64-w64-mingw32/lib"
test -f "$target_lib/libcrypt32.a"
ln -s libcrypt32.a "$target_lib/libCrypt32.a"
source "$repo/interpreter/setup.sh"
cd "$stage"
cabal_pkg=cabal-install-3.16.1.0-aarch64-linux-deb12.tar.xz
curl -fsSL --retry 3 "https://downloads.haskell.org/~cabal/cabal-install-3.16.1.0/$cabal_pkg" -o "$cabal_pkg"
curl -fsSL --retry 3 https://codeload.github.com/jgm/pandoc/tar.gz/3dde36a9ddd68b8677397d9c59c891d9b8763b89 -o pandoc.tar.gz
sha256sum --check <<'HASHES'
41d8fc43de1c652c00d85799d0273f8b6600bc71603126bc651ca4e3917a1b84  cabal-install-3.16.1.0-aarch64-linux-deb12.tar.xz
7af064b201d137217032419806a8953afaa946dbee87db9d6f15b2ef0773ea0b  pandoc.tar.gz
HASHES
tar -xf "$cabal_pkg" -C "$stage" cabal
mkdir pandoc
tar -xf pandoc.tar.gz --strip-components=1 -C pandoc
cd pandoc
python3 "$repo/hackage-arm64.py"
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends alex happy
evidence="$GITHUB_WORKSPACE/native-evidence"
mkdir -p "$evidence/resources"
python3 "$repo/embed-native.py" . "$evidence/resources/resources.json"
ghc=aarch64-unknown-mingw32-ghc
linker_flags=("-optl-fuse-ld=$prefix-ld" -optl--rtlib=compiler-rt)
"$ghc" "${linker_flags[@]}" -isrc -O0 "$repo/ResourceCheck.hs" -outputdir "$stage/resources-build" -o "$evidence/resources/resources.exe"
file "$evidence/resources/resources.exe"
# Keep Cabal's signed Hackage repository metadata and pin solver input time.
cat > cabal.project.local <<CABAL
packages: arm64-packages/Glob-0.10.2 arm64-packages/hsc2hs-0.68.10 arm64-packages/crypton-2.2.7 arm64-packages/xml-conduit-1.10.1.0
index-state: 2026-11-29T00:00:00Z
constraints: time installed, text installed
allow-newer: *:time, cborg:containers, cborg:base, serialise:base, serialise:containers
with-compiler: $stage/install/bin/$ghc
with-hc-pkg: $stage/install/bin/aarch64-unknown-mingw32-ghc-pkg
package *
  ghc-options: ${linker_flags[*]} -optcxx--target=aarch64-w64-mingw32 -optcxx-stdlib=libc++ -fexternal-interpreter -pgmi $repo/interpreter/wine-iserv.py
package pandoc-cli
  flags: -server
package pandoc
  flags: +embed_data_files
package lua
  flags: +cross-compile
package digest
  flags: -pkg-config
CABAL
# Cabal also probes unqualified program names when setting up the compiler.
mkdir -p "$stage/cabal-bin"
for tool in ghc ghc-pkg hsc2hs; do
  ln -s "$(command -v aarch64-unknown-mingw32-$tool)" "$stage/cabal-bin/$tool"
done
# The cross GHC supplies the "unknown" vendor triple to package configure
# scripts. LLVM MinGW selects the host ld and libstdc++ with that triple.
export PANDOC_CLANG="$CC"
cat > "$stage/cabal-bin/cabal-target-cc" <<'WRAPPER'
#!/bin/sh
exec "$PANDOC_CLANG" "$@" --target=aarch64-w64-mingw32
WRAPPER
chmod +x "$stage/cabal-bin/cabal-target-cc"
export CC="$stage/cabal-bin/cabal-target-cc"
export PATH="$stage/cabal-bin:$PATH"
ghc-pkg --version
"$stage/cabal" update
flags=(--with-compiler="$(command -v $ghc)" --with-hc-pkg="$(command -v ghc-pkg)" 
       --with-alex="$(command -v alex)" --with-happy="$(command -v happy)"
       --extra-lib-dirs="$stage/toolchain/aarch64-w64-mingw32/lib"
       --with-hsc2hs="$stage/install/bin/aarch64-unknown-mingw32-hsc2hs" --with-gcc="$CC" --with-ar="$AR")
"$stage/cabal" build --dry-run --disable-optimization -v2 "${flags[@]}" pandoc-cli:exe:pandoc
cp dist-newstyle/cache/plan.json "$evidence/plan.json"
export CABAL_BUILD_LOGDIR="$stage/logs"
show_configure_errors() {
  while IFS= read -r -d '' log; do
    echo "$log"
    grep -A12 -F 'checking whether the C compiler works' "$log" || true
  done < <(find dist-newstyle -name config.log -print0)
}
trap show_configure_errors ERR
"$stage/cabal" build --keep-going -j4 --disable-optimization "${flags[@]}" pandoc-cli:exe:pandoc 2>&1 | tee "$evidence/cabal-build.log"
exe=$("$stage/cabal" list-bin --disable-optimization "${flags[@]}" pandoc-cli:exe:pandoc)
mkdir -p "$evidence/app"
cp "$exe" "$evidence/app/pandoc.exe"
file "$evidence/app/pandoc.exe"
python3 "$repo/copy-toolchain-dlls.py" "$stage/toolchain/bin/llvm-readobj" \
  "$evidence/app/pandoc.exe" "$stage/toolchain/aarch64-w64-mingw32/bin"
