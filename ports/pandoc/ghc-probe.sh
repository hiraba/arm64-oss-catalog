#!/usr/bin/env bash
# Probe the ordinary GHC target and the Template Haskell splice needed by Pandoc.
set -euo pipefail
stage=${RUNNER_TEMP:?}/pandoc-cross
mkdir -p "$stage/toolchain" "$stage/compiler" "$stage/test"
cd "$stage"
ghc_archive=ghc-aarch64-linux-deb12-wine-int_native-cross_aarch64-unknown-mingw32-validate.tar.xz
curl -fLsS --retry 3 "https://gitlab.haskell.org/api/v4/projects/1/jobs/2700691/artifacts/$ghc_archive" -o compiler.tar.xz
llvm=llvm-mingw-20261117-ucrt-ubuntu-22.04-aarch64.tar.xz
curl -fLsS --retry 3 "https://github.com/mstorsjo/llvm-mingw/releases/download/20261117/$llvm" -o llvm.tar.xz
sha256sum --check <<'CHECKSUMS'
be630cc30192beb85d8b972b3e764c6d6316db50d4e743f682fc4bc3e6d850c8  compiler.tar.xz
6d9442ead9ace3b3e4c3389bfef69f93f873305e0705e6cc60978ac895320872  llvm.tar.xz
CHECKSUMS
tar xf compiler.tar.xz -C compiler --strip-components=1
tar xf llvm.tar.xz -C toolchain --strip-components=1
export PATH="$stage/toolchain/bin:$stage/install/bin:$PATH"
prefix="$stage/toolchain/bin/aarch64-w64-mingw32"
export CC="$prefix-clang" CXX="$prefix-clang++" AR="$prefix-llvm-ar"
export LD="$prefix-ld" NM="$prefix-nm" RANLIB="$prefix-llvm-ranlib"
export OBJDUMP="$prefix-objdump" OBJCOPY="$prefix-objcopy" STRIP="$prefix-strip"
# COFF lld has no relocatable (-r) link. The GHC Windows CI config disables it.
export MergeObjsCmd='' WindresCmd="$prefix-windres" LLVMAS="$prefix-clang"
cd compiler
./configure --prefix="$stage/install" --host="$(sh config.guess)" --target=aarch64-unknown-mingw32 >& "$stage/configure.log" || { tail -80 "$stage/configure.log"; exit 1; }
make install >& "$stage/install.log" || { tail -80 "$stage/install.log"; exit 1; }
cd "$stage/test"
ghc=aarch64-unknown-mingw32-ghc
linker_flags=("-optl-fuse-ld=$prefix-ld" -optl--rtlib=compiler-rt)
"$ghc" --version
"$ghc" --info | grep -E 'Have interpreter|Stage' || true
printf '%s\n' 'main = putStrLn "ARM64"' > Main.hs
"$ghc" "${linker_flags[@]}" Main.hs -o plain.exe
file plain.exe
# Exercise the target-side GHC object loader separately from proxy transport.
cat > LoadObject.hs <<'HASKELL'
module Main where
import Control.Monad (unless)
import GHCi.ObjLink (ShouldRetainCAFs(RetainCAFs), initObjLinker, loadObj, resolveObjs)
main :: IO ()
main = do
  initObjLinker RetainCAFs
  loadObj "relocation.obj"
  linked <- resolveObjs
  unless linked (fail "GHCi could not resolve the ARM64 COFF object")
HASKELL
cat > relocation.c <<'C'
int port_value = 42;
int read_port_value(void) { return port_value; }
C
"$CC" -c -O1 relocation.c -o relocation.obj
"$OBJDUMP" -r relocation.obj
"$ghc" -package ghci "${linker_flags[@]}" LoadObject.hs -o load-object.exe
mkdir -p "$GITHUB_WORKSPACE/ghc-target-test"
cp plain.exe load-object.exe relocation.obj "$GITHUB_WORKSPACE/ghc-target-test/"
# The compiler's stock TCP entry point imports Remote.Slave.
curl -fLsS --retry 3 "https://raw.githubusercontent.com/ghc/ghc/9033629ce22a4688976e97143a50ff0c7e5a9653/utils/remote-iserv/src/Cli.hs" -o RemoteCli.hs
if ! "$ghc" -package ghci "${linker_flags[@]}" RemoteCli.hs -o remote-iserv.exe; then
  echo "The upstream remote-iserv entry point did not compile against the pinned ghci."
fi
cat > Splice.hs <<'HASKELL'
{-# LANGUAGE TemplateHaskell #-}
module Main where
main :: IO ()
main = putStrLn $( [| "ARM64" |] )
HASKELL
if ! "$ghc" "${linker_flags[@]}" -fforce-recomp Splice.hs -o splice.exe; then
  "$ghc" "${linker_flags[@]}" -fexternal-interpreter -fforce-recomp Splice.hs -o splice.exe
fi
file splice.exe
