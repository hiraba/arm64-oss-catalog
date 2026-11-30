module Main where

import Control.Monad (forM_)
import qualified Data.ByteString as B
import System.Directory (createDirectoryIfMissing)
import System.FilePath ((</>), takeDirectory)
import Text.Pandoc.Data.BakedIn (dataFiles)

main :: IO ()
main = forM_ dataFiles $ \(name, bytes) -> do
  let destination = "extracted" </> name
  createDirectoryIfMissing True (takeDirectory destination)
  B.writeFile destination bytes
