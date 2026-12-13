"""Tests use synthetic data only; no real recordings are needed."""
import array
import contextlib
import io
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

    def pcm(self, name):
        return subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(self.dir / name),
             "-ar", "8000", "-ac", "1", "-f", "s16le", "-"],
            capture_output=True, check=True).stdout

    def damage(self, frames, first, count):
        data = bytearray(make_cvf(frames))
        for i in range(first, first + count):
            data[cvf2mp3.HEADER + i * cvf2mp3.FRAME] &= 0xFC  # frame type 0 instead of 1
        self.src.write_bytes(data)

    def test_replaces_damaged_frames_with_silence(self):
        self.damage(200, 100, 20)  # 0.6 s of damage starting at 3.0 s
        self.assertIn("20 damaged frame(s)", self.convert())
        pcm = self.pcm("voice é 1.mp3")
        self.assertAlmostEqual(len(pcm) / 16000, 6, delta=0.2)
        gap = array.array("h", pcm[int(3.2 * 16000):int(3.5 * 16000)])
        self.assertLess(max(map(abs, gap)), 50)  # full scale is 32767
        self.assertTrue(any(pcm[int(4 * 16000):]))

    def test_rejects_mostly_damaged_file(self):
        self.damage(100, 0, 25)
        self.assertIn("OK", self.convert())
        self.src.with_suffix(".mp3").unlink()
        self.damage(100, 0, 26)
        with self.assertRaisesRegex(ValueError, "not supported"):
            self.convert()

    def test_mp3_gets_source_date(self):
        self.src.write_bytes(make_cvf(10))
        os.utime(self.src, (1_000_000_000, 1_000_000_000))
        self.convert()
        self.assertEqual(1_000_000_000, self.src.with_suffix(".mp3").stat().st_mtime)

    def test_ffmpeg_failure_is_short_and_leaves_nothing(self):
        self.src.write_bytes(make_cvf(10))
        with mock.patch.object(cvf2mp3, "CLEAN_FILTER", "no_such_filter"):
            with self.assertRaisesRegex(ValueError, "^FFmpeg could not"):
                self.convert(clean=True)
        self.assertEqual([self.src], list(self.dir.iterdir()))

    def test_folder_skips_dot_files(self):
        self.src.write_bytes(make_cvf(10))
        (self.dir / "._voice.cvf").write_bytes(b"macOS metadata")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.dir)], capture_output=True)
        self.assertEqual(0, result.returncode)
        self.assertNotIn(b"ERROR", result.stdout)

    @unittest.skipUnless(os.name == "nt", "Windows command-line quoting")
    def test_folder_path_ending_in_backslash(self):
        self.assertEqual(Path("E:\\"), cvf2mp3.user_path('E:"'))
        self.src.write_bytes(make_cvf(10))
        result = subprocess.run(f'"{sys.executable}" "{SCRIPT}" "{self.dir}\\"', capture_output=True)
        self.assertEqual(0, result.returncode, result.stdout)
        self.assertTrue(self.src.with_suffix(".mp3").exists())

    @unittest.skipUnless(os.name == "nt", "Windows launchers")
    def test_launchers_show_hint_without_files(self):
        for name in ("Convert to MP3.bat", "Convert to MP3 (clean).bat"):
            with self.subTest(name):
                result = subprocess.run(
                    f'cmd /d /c ""{SCRIPT.with_name(name)}""', capture_output=True,
                    stdin=subprocess.DEVNULL, env={**os.environ, "USERPROFILE": str(self.dir)})
                self.assertIn(b"Drop .cvf files", result.stdout)
                self.assertEqual([], list(self.dir.iterdir()))


if __name__ == "__main__":
    unittest.main()
