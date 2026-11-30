{-# LANGUAGE ForeignFunctionInterface #-}
module Main where
import Control.Monad (unless)
import Data.Word (Word16)
import Foreign.Ptr
import Foreign.Storable (peek)
import GHCi.ObjLink

foreign import ccall "dynamic" readLast :: FunPtr (IO Word16) -> IO Word16
foreign import ccall "dynamic" getTail :: FunPtr (IO (Ptr Word16)) -> IO (Ptr Word16)

main :: IO ()
main = do
  initObjLinker RetainCAFs
  loadObj "resources.obj"
  ok <- resolveObjs
  unless ok (fail "Failed to resolve the embedded resource references")
  Just lastAddr <- lookupSymbol "pandoc_last"
  Just tailAddr <- lookupSymbol "pandoc_tail"
  lastUnit <- readLast (castPtrToFunPtr lastAddr)
  tailUnit <- getTail (castPtrToFunPtr tailAddr) >>= peek
  unless ((lastUnit, tailUnit) == (0x6587, 7)) (fail "Wrong resource address")
  putStrLn "GHC on Windows ARM64 resolved and read both embedded resource references."
