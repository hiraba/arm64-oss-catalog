"""Exercise the shipped codec programs without compiling any code."""
import argparse
import os
from pathlib import Path
import platform
import re
import struct
import subprocess
import tempfile
import wave

PROGRAMS = {
    "lz4": ["lz4"],
    "wavpack": ["wavpack", "wvunpack", "wvgain", "wvtag"],
    "flac": ["flac", "metaflac"],
}


def verify(project, directory):
    if platform.machine().lower() not in {"aarch64", "arm64"}:
        raise RuntimeError("Native ARM64 verification requires an ARM64 Python interpreter")
    programs = {}
    for name in PROGRAMS[project]:
        path = (directory / (name + (".exe" if os.name == "nt" else ""))).resolve()
        if os.name == "nt":
            header = path.read_bytes()
            offset = struct.unpack_from("<I", header, 60)[0]
            assert header[offset:offset + 6] == b"PE\0\0\x64\xaa", path
        else:
            subprocess.run(["lipo", path, "-verify_arch", "arm64"], check=True)
            linked = subprocess.check_output(["otool", "-L", path], text=True).splitlines()[1:]
            assert all(re.match(r"\s*(/usr/lib/|/System/Library/)", line) for line in linked), linked
        programs[name] = str(path)

    with tempfile.TemporaryDirectory(prefix="codec check ") as temp:
        work = Path(temp)

        def run(name, *args):
            return subprocess.run([programs[name], *args], cwd=work, check=True, timeout=90,
                                  stdout=subprocess.PIPE).stdout

        if project == "lz4":
            original = bytes(range(256)) * 1024 + bytes(257)
            (work / "example.bin").write_bytes(original)
            run("lz4", "-q", "-9", "example.bin", "example.lz4")
            assert (work / "example.lz4").read_bytes()[:4] == bytes.fromhex("04224d18")
            run("lz4", "-q", "-t", "example.lz4")
            run("lz4", "-d", "-q", "example.lz4", "copy.bin")
            assert (work / "copy.bin").read_bytes() == original
        else:
            samples = b"".join(struct.pack("<hh", i % 8192 - 4096, 4096 - i % 8192) for i in range(48000))
            with wave.open(str(work / "stereo.wav"), "wb") as wav:
                wav.setparams((2, 2, 48000, 48000, "NONE", ""))
                wav.writeframes(samples)
            if project == "wavpack":
                run("wavpack", "-q", "-h", "-m", "stereo.wav", "-o", "audio.wv")
                run("wvunpack", "-q", "-v", "audio.wv")
                run("wvtag", "-q", "-w", "TITLE=Arm test", "audio.wv")
                assert run("wvtag", "-x", "TITLE", "audio.wv").strip() == b"Arm test"
                run("wvgain", "-q", "-d", "audio.wv")
                run("wvunpack", "-q", "audio.wv", "-o", "copy.wav")
            else:
                run("flac", "-s", "-V", "--threads=2", "stereo.wav", "-o", "audio.flac")
                run("metaflac", "--set-tag=TITLE=Arm test", "audio.flac")
                assert run("metaflac", "--show-tag=TITLE", "audio.flac").strip() == b"TITLE=Arm test"
                run("flac", "-s", "-d", "audio.flac", "-o", "copy.wav")
                run("flac", "-s", "--ogg", "stereo.wav", "-o", "sound.oga")
                assert (work / "sound.oga").read_bytes()[:4] == b"OggS"
                run("flac", "-s", "-d", "sound.oga", "-o", "ogg-copy.wav")
            for output in work.glob("*copy.wav"):
                with wave.open(str(output), "rb") as wav:
                    assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (2, 2, 48000)
                    assert wav.readframes(wav.getnframes()) == samples
            assert (work / "copy.wav").is_file()
            if project == "flac":
                assert (work / "ogg-copy.wav").is_file()
    print(f"{project}: packaged ARM64 functional checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROGRAMS)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    verify(args.project, args.package)
