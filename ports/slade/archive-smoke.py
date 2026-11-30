"""Open an original one-lump PWAD with a packaged SLADE editor in portable mode."""
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def main():
    editor = Path(sys.argv[1]).resolve(strict=True)
    log = editor.parent / "config" / "slade3.log"
    with tempfile.TemporaryDirectory() as tmp:
        wad = Path(tmp).resolve() / "arm64-probe.wad"
        payload = b"ARM64 port\n"
        wad.write_bytes(
            struct.pack("<4sII", b"PWAD", 1, 12 + len(payload))
            + payload + struct.pack("<II8s", 12, len(payload), b"README")
        )
        editor_process = subprocess.Popen(
            [editor, "--portable", "--nosplash", wad], cwd=editor.parent
        )
        try:
            for _ in range(90):
                if editor_process.poll() is not None:
                    raise RuntimeError(f"Editor exited with {editor_process.returncode}")
                if log.exists():
                    content = log.read_text(encoding="utf-8", errors="replace")
                    if ("arm64-probe.wad" in content and "SLADE Initialisation OK" in content
                            and (sys.platform != "win32" or "ARM64 Windows Build" in content)):
                        print(content)
                        return
                time.sleep(1)
            raise RuntimeError(log.read_text(errors="replace") if log.exists() else "No editor log")
        finally:
            editor_process.terminate()
            try:
                editor_process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                editor_process.kill()
                editor_process.wait()


if __name__ == "__main__":
    main()
