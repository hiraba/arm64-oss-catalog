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
# Exercise the same upstream file embedding implementation used in Pandoc.
curl -fsSL --retry 3 https://hackage-content.haskell.org/package/file-embed-0.0.16.0.tar.gz -o file-embed.tar.gz
echo '5f18672eff936355557cdd163905451205d7ee22742edac313dd27cf42a3f415  file-embed.tar.gz' | sha256sum --check
tar -xf file-embed.tar.gz
printf '\000\101\377\015\012' > binary-resource.bin
cat > ReadBytes.hs <<'HS'
import qualified Data.ByteString as B
main :: IO ()
main = B.readFile "binary-resource.bin" >>= B.writeFile "ordinary-read.bin"
HS
"$ghc" "${flags[@]}" -rtsopts -with-rtsopts=--io-manager=win32-legacy ReadBytes.hs -o read-bytes.exe
"$PANDOC_WINE" read-bytes.exe
cmp binary-resource.bin ordinary-read.bin
export PANDOC_ISERV_PROBE=binary-resource.bin
cat > Direct.hs <<'HS'
{-# LANGUAGE TemplateHaskell #-}
import qualified Data.ByteString as B
import Control.Monad (unless)
import Language.Haskell.TH
import System.IO
main :: IO ()
main = print $(do
  runIO $ do
    content <- withBinaryFile "binary-resource.bin" ReadMode (\h -> B.hGetContents h >>= pure . B.unpack)
    unless (content == [0,65,255,13,10]) (fail (show content))
    hPutStrLn stderr "direct splice verified all bytes"
  [| 5 :: Int |])
HS
"$ghc" "${flags[@]}" -fexternal-interpreter -pgmi "$src/wine-iserv.py" \
  Direct.hs -o direct.exe
"$PANDOC_WINE" direct.exe
cat > Embed.hs <<'HS'
{-# LANGUAGE TemplateHaskell #-}
module Main where
import qualified Data.ByteString as B
import Data.FileEmbed (embedFile)
main :: IO ()
main = B.writeFile "recovered.bin" $(embedFile "binary-resource.bin")
HS
"$ghc" "${flags[@]}" -fexternal-interpreter -pgmi "$src/wine-iserv.py" \
  -fobject-code -ifile-embed-0.0.16.0 \
  -package template-haskell -package directory -package bytestring -package filepath \
  -rtsopts -with-rtsopts=--io-manager=win32-legacy Embed.hs -o embed.exe
"$PANDOC_WINE" embed.exe
cmp binary-resource.bin recovered.bin
