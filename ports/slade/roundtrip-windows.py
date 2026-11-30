"""Exercise SLADE's real Windows GUI on a disposable copy using its Lua console."""
import ctypes
from contextlib import closing
from ctypes import wintypes as win
from pathlib import Path
import shutil
import sqlite3
import struct
import subprocess
import sys
import tempfile
import time

user = ctypes.WinDLL("user32", use_last_error=True)
user.GetMenu.argtypes, user.GetMenu.restype = [win.HWND], win.HMENU
user.GetSubMenu.argtypes, user.GetSubMenu.restype = [win.HMENU, ctypes.c_int], win.HMENU
user.GetMenuItemCount.argtypes = [win.HMENU]
user.GetMenuItemID.argtypes = [win.HMENU, ctypes.c_int]
user.GetMenuStringW.argtypes = [win.HMENU, win.UINT, win.LPWSTR, ctypes.c_int, win.UINT]
user.GetWindowTextW.argtypes = [win.HWND, win.LPWSTR, ctypes.c_int]
user.PostMessageW.argtypes = [win.HWND, win.UINT, win.WPARAM, win.LPARAM]
user.SendMessageW.argtypes = [win.HWND, win.UINT, win.WPARAM, ctypes.c_void_p]
user.GetWindowThreadProcessId.argtypes = [win.HWND, ctypes.POINTER(win.DWORD)]
user.IsWindowVisible.argtypes = [win.HWND]
user.GetClassNameW.argtypes = [win.HWND, win.LPWSTR, ctypes.c_int]
callback_type = ctypes.WINFUNCTYPE(win.BOOL, win.HWND, win.LPARAM)
user.EnumWindows.argtypes = [callback_type, win.LPARAM]
user.EnumChildWindows.argtypes = [win.HWND, callback_type, win.LPARAM]


def windows(pid, frame=None):
    found = []
    @callback_type
    def collect(hwnd, _):
        owner = win.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user.IsWindowVisible(hwnd):
            found.append(hwnd)
        return True
    if frame:
        user.EnumChildWindows(frame, collect, 0)
    else:
        user.EnumWindows(collect, 0)
    return found


def console_id(menu):
    for index in range(user.GetMenuItemCount(menu)):
        child = user.GetSubMenu(menu, index)
        if child:
            command = console_id(child)
            if command:
                return command
        title = ctypes.create_unicode_buffer(150)
        user.GetMenuStringW(menu, index, title, len(title), 0x400)  # MF_BYPOSITION
        if title.value.replace("&", "").split("\t")[0].strip() == "Console":
            return user.GetMenuItemID(menu, index)
    return None


def wait_log(editor, text):
    log = editor.parent / "config" / "slade3.log"
    for _ in range(70):
        if log.exists() and text in log.read_text(errors="replace"):
            return
        time.sleep(1)
    raise RuntimeError(log.read_text(errors="replace") if log.exists() else "Missing log")


def start(editor, directory):
    return subprocess.Popen([editor, "--portable", "--nosplash", "--debug", directory / "original.wad"], cwd=directory)


def roundtrip(package):
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        editor = directory / "SLADE.exe"
        shutil.copy2(package / "SLADE.exe", editor)
        shutil.copy2(package / "slade.pk3", directory)
        shutil.copy2(Path(__file__).with_name("roundtrip.lua"), directory)
        source = struct.pack("<4sII4sII8s", b"PWAD", 1, 16, b"Test", 12, 4, b"README")
        (directory / "original.wad").write_bytes(source)

        # Create and configure the application's private first-run database.
        proc = start(editor, directory)
        try:
            wait_log(editor, "SLADE Initialisation OK")
        finally:
            proc.kill()
            proc.wait()
        with closing(sqlite3.connect(directory / "config/slade.sqlite")) as db:
            db.execute("UPDATE ui_state SET value=1 WHERE name='SetupWizardRun' AND archive_id IS NULL")
            db.commit()
        (directory / "config/slade3.log").unlink()
        proc = start(editor, directory)
        try:
            wait_log(editor, "SLADE Initialisation OK")
            time.sleep(2)
            frames = [(h, console_id(user.GetMenu(h))) for h in windows(proc.pid) if user.GetMenu(h)]
            frame, command = next(pair for pair in frames if pair[1])
            user.PostMessageW(frame, 0x0111, command, 0)  # WM_COMMAND
            time.sleep(1)
            for child in windows(proc.pid, frame):
                classname = ctypes.create_unicode_buffer(80)
                user.GetClassNameW(child, classname, len(classname))
                if classname.value.lower() == "edit":
                    user.SendMessageW(child, 0x000C, 0, ctypes.c_wchar_p('script_file "roundtrip.lua"'))
                    user.PostMessageW(child, 0x0100, 13, 0x001c0001)
                    user.PostMessageW(child, 0x0101, 13, 0xc01c0001)
            wait_log(editor, "ARM64 WAD edit/save/reopen passed")
            edited = (directory / "saved.wad").read_bytes()
            kind, count, table = struct.unpack_from("<4sII", edited)
            pos, size, name = struct.unpack_from("<II8s", edited, table)
            assert kind == b"PWAD" and count == 1 and name.rstrip(b"\0") == b"EDITED"
            assert edited[pos:pos + size] == b"ARM64 edit"
            print("SLADE edited, saved and reopened the PWAD. Independent directory and payload checks passed.")
        finally:
            proc.kill()
            proc.wait()


if __name__ == "__main__":
    roundtrip(Path(sys.argv[1]).resolve())
