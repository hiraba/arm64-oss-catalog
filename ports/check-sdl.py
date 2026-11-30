"""Check the packaged SDL2 compatibility library against its bundled SDL3 on Windows."""
import ctypes
import os
import sys
from pathlib import Path

directory = Path(sys.argv[1]).resolve()
with os.add_dll_directory(str(directory)):
    # A Python-based probe has a different application directory from binjgb.exe.
    # Load the private SDL3 first so the compatibility library resolves the same DLL.
    sdl3 = ctypes.CDLL(str(directory / "SDL3.dll"))
    sdl2 = ctypes.CDLL(str(directory / "SDL2.dll"))
    assert sdl3.SDL_GetNumVideoDrivers() > 0
    assert sdl2.SDL_GetNumVideoDrivers() > 0
