#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
source "$src/../cross-env.sh"
source "$src/setup.sh"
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
