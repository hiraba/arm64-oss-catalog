{-# LANGUAGE GADTs #-}
module Main (main) where

import Control.Exception (uninterruptibleMask)
import Control.Monad (forM_, unless)
import Data.Word (Word32)
import Foreign.C.Error (resetErrno)
import Foreign.C.Types (CInt(..))
import qualified Data.Map.Strict as Map
import qualified Data.ByteString as Bytes
import GHCi.ObjLink (ShouldRetainCAFs(RetainCAFs), initObjLinker, loadDLL)
import GHCi.Message (Message(..), Msg(..), mkPipeFromHandles)
import GHCi.Server (serv)
import GHCi.Signals (installSignalHandlers)
import System.Environment (getEnv)
import qualified Data.Set as Set
import System.IO (hSetBinaryMode, stdin, stdout)

-- Wine exposes the Linux root as drive Z. Search names such as ws2_32
-- stay unmodified so the regular Windows loader can resolve them.
targetPath :: FilePath -> FilePath
targetPath name@('/':_) = "Z:" ++ map slash name
  where slash '/' = '\\'
        slash c   = c
targetPath name = name

mapPath :: Map.Map FilePath [String] -> Set.Set FilePath -> Msg -> IO Msg
mapPath modules linked (Msg (LoadArchive p))
  | Set.member p linked = pure (Msg (FreeHValueRefs []))
  | Just dlls <- Map.lookup p modules = do
      forM_ dlls $ \dll -> loadDLL dll >>= either fail (const (pure ()))
      pure (Msg (FreeHValueRefs []))
mapPath _ _ (Msg msg) = pure $ Msg $ case msg of
  LoadDLL p -> LoadDLL (targetPath p)
  LoadArchive p -> LoadArchive (targetPath p)
  LoadObj p -> LoadObj (targetPath p)
  UnloadObj p -> UnloadObj (targetPath p)
  AddLibrarySearchPath p -> AddLibrarySearchPath (targetPath p)
  FindSystemLibrary p -> FindSystemLibrary (targetPath p)
  other -> other

foreign import ccall unsafe "SetLastError" setLastError :: Word32 -> IO ()
foreign import ccall unsafe "register_arm64_symbols" registerSymbols :: IO CInt

main :: IO ()
main = do
  hSetBinaryMode stdin True
  hSetBinaryMode stdout True
  installSignalHandlers
  initObjLinker RetainCAFs
  registered <- registerSymbols
  unless (registered /= 0) (fail "Could not register prelinked symbols")
  manifest <- getEnv "PANDOC_ISERV_ARCHIVES"
  let packageManifest = targetPath manifest
      verifyBinaryIO = do
        contents <- Bytes.readFile packageManifest
        unless (Bytes.length contents > 0) (fail "Empty prelinked package manifest")
  verifyBinaryIO
  linked <- Set.fromList . lines <$> readFile packageManifest
  imports <- lines <$> readFile (targetPath (manifest ++ ".imports"))
  let modules = Map.fromListWith (++) [(p, [dll]) | row <- imports, let (p, rest) = break (== '\t') row, '\t':dll <- [rest]]
  pipe <- mkPipeFromHandles stdin stdout
  let hook msg = do
        case msg of
          Msg (RunTH _ _ _ _) -> do
            verifyBinaryIO
            -- Wine returns ERROR_INVALID_PARAMETER for the RTS extended path
            -- passed to AddDllDirectory. Start each TH action with clean errors.
            resetErrno
            setLastError 0
          _ -> pure ()
        mapPath modules linked msg
  uninterruptibleMask $ \restore -> serv False hook pipe restore
