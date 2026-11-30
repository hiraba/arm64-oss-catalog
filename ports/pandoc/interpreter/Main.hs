{-# LANGUAGE GADTs #-}
module Main (main) where

import Control.Exception (uninterruptibleMask)
import GHCi.Message (Message(..), Msg(..), mkPipeFromHandles)
import GHCi.Server (serv)
import GHCi.Signals (installSignalHandlers)
import System.IO (hSetBinaryMode, stdin, stdout)

-- Wine exposes the Linux root as drive Z. Search names such as ws2_32
-- stay unmodified so the regular Windows loader can resolve them.
targetPath :: FilePath -> FilePath
targetPath name@('/':_) = "Z:" ++ map slash name
  where slash '/' = '\\'
        slash c   = c
targetPath name = name

mapPath :: Msg -> IO Msg
mapPath (Msg msg) = pure $ Msg $ case msg of
  LoadDLL p -> LoadDLL (targetPath p)
  LoadArchive p -> LoadArchive (targetPath p)
  LoadObj p -> LoadObj (targetPath p)
  UnloadObj p -> UnloadObj (targetPath p)
  AddLibrarySearchPath p -> AddLibrarySearchPath (targetPath p)
  FindSystemLibrary p -> FindSystemLibrary (targetPath p)
  other -> other

main :: IO ()
main = do
  hSetBinaryMode stdin True
  hSetBinaryMode stdout True
  installSignalHandlers
  pipe <- mkPipeFromHandles stdin stdout
  uninterruptibleMask $ \restore -> serv False mapPath pipe restore
