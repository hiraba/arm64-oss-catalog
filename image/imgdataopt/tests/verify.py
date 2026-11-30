"""Exercise the release binary using only Python's standard library."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "png_test"


class BinaryTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name)

    def invoke(self, *args, check=True):
        return subprocess.run([self.binary, *args], cwd=self.work, check=check,
                              capture_output=True, timeout=30)

    def test_intel_reference(self):
        cases = {}
        for line in (ROOT / "tests/intel-output.sha256").read_text().splitlines():
            digest, name = line.split("  ")
            cases[name] = digest
        self.assertEqual(set(cases), {p.name for p in FIXTURES.glob("*.png")
                                      if not p.name.startswith("png_test.tmp.")})
        out = self.work / "out.png"
        for name, digest in cases.items():
            with self.subTest(image=name):
                self.invoke(FIXTURES / name, out)
                self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(), digest)

    def test_help_and_version(self):
        self.assertIn(b"Usage:", self.invoke("--help").stdout)
        version = (ROOT / "version.h").read_text().split('"')[1].encode()
        self.assertEqual(self.invoke("--version").stdout.strip(), b"imgdataopt arm64 port " + version)

    def test_unicode_round_trip(self):
        pixels = (FIXTURES / "hello.rgb8.ppm").read_bytes()
        src = self.work / "入力 画像.ppm"
        dst = self.work / "変換 🎨.png"
        src.write_bytes(pixels)
        self.invoke(src, dst)
        self.invoke(dst, "decoded.ppm")
        self.assertEqual((self.work / "decoded.ppm").read_bytes(), pixels)
        self.assertEqual(src.read_bytes(), pixels)

    def test_cli_failures(self):
        for args in [[], ["--unknown"], ["missing.png", "out.png"],
                     [FIXTURES / "hello.rgb8.ppm", "unknown.format"]]:
            with self.subTest(args=args):
                result = self.invoke(*args, check=False)
                self.assertEqual(result.returncode, 120)
                self.assertIn(b"fatal:", result.stderr)
                self.assertFalse((self.work / "out.png").exists())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    BinaryTests.binary = parser.parse_args().binary.resolve(strict=True)
    unittest.main(argv=["verify"], verbosity=2)
