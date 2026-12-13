"""Tests use synthetic data only; no real recordings are needed."""
import contextlib
import io
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import imageio_ffmpeg

import cvf2mp3

SCRIPT = Path(cvf2mp3.__file__)


def make_cvf(frames: int, rate_bits: int = 1) -> bytes:
    rng = random.Random(0)
    header = cvf2mp3.MAGIC.ljust(cvf2mp3.HEADER, b"\0")
    return header + b"".join(
        bytes([rng.randrange(64) << 2 | rate_bits]) + rng.randbytes(cvf2mp3.FRAME - 1)
        for _ in range(frames))


class ConvertTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.src = self.dir / "voice é 1.cvf"

    def convert(self, clean=False):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            cvf2mp3.convert(self.src, clean)
        return out.getvalue()

    def assert_rejected(self, data, message):
        self.src.write_bytes(data)
        with self.assertRaisesRegex(ValueError, message):
            self.convert()
        self.assertEqual([self.src], list(self.dir.iterdir()))

    def test_converts_with_expected_duration(self):
        data = make_cvf(200) + b"\1"  # 6 s plus an incomplete frame
        self.src.write_bytes(data)
        for clean, name in ((False, "voice é 1.mp3"), (True, "voice é 1 - cleaned.mp3")):
            with self.subTest(clean=clean):
                self.convert(clean)
                pcm = subprocess.run(
                    [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(self.dir / name),
                     "-ar", "8000", "-ac", "1", "-f", "s16le", "-"],
                    capture_output=True, check=True).stdout
                self.assertAlmostEqual(len(pcm) / 16000, 6, delta=0.2)
                self.assertTrue(any(pcm))
        self.assertEqual(data, self.src.read_bytes())
        self.assertFalse(list(self.dir.glob("*.part")))

    def test_keeps_existing_mp3(self):
        self.src.write_bytes(make_cvf(10))
        out = self.src.with_suffix(".mp3")
        out.write_bytes(b"keep")
        self.assertIn("SKIPPED", self.convert())
        self.assertEqual(b"keep", out.read_bytes())

    def test_rejects_unsupported_files(self):
        self.assert_rejected(b"RIFF" + bytes(200), "signature")
        self.assert_rejected(make_cvf(0), "no audio")
        self.assert_rejected(make_cvf(10, rate_bits=0), "not supported")

    def test_folder_continues_after_error(self):
        (self.dir / "a.cvf").write_bytes(b"bad")
        (self.dir / "b.CVF").write_bytes(make_cvf(10))
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.dir)], capture_output=True)
        self.assertEqual(1, result.returncode)
        self.assertIn(b"ERROR", result.stdout)
        self.assertTrue((self.dir / "b.mp3").exists())


if __name__ == "__main__":
    unittest.main()
