#!/usr/bin/env bash
# Probe the ordinary GHC target and the Template Haskell splice needed by Pandoc.
set -euo pipefail
source "$(dirname "$0")/cross-env.sh"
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
