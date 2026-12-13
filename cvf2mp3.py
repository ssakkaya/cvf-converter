"""Convert .cvf voice recordings (Samsung SVR-S1330 "Voice Pen") to MP3.

Usage:
  python cvf2mp3.py <file.cvf | folder> [...]           plain conversion
  python cvf2mp3.py --clean <file.cvf | folder> [...]   conversion with audio clean-up

The MP3 is written next to the source file. Source files are never modified
and existing MP3 files are never overwritten.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

__version__ = "1.0.0"

MAGIC = b"COWONVF"
HEADER = 80  # header size; the rest is raw G.723.1 (5.3 kbit/s, 8 kHz mono)
FRAME = 20  # bytes; each frame holds 30 ms
RATE_BITS = 1  # lowest two bits of a frame's first byte: 1 = 5.3 kbit/s

CLEAN_FILTER = ",".join([
    "aresample=16000",
    "highpass=f=120",                        # rumble
    "afftdn=nr=12:nf=-35:tn=1",              # constant hiss
    "equalizer=f=250:t=q:w=1:g=-3",          # muddiness
    "equalizer=f=2600:t=q:w=1:g=4",          # speech clarity
    "dynaudnorm=f=300:g=15:p=0.7:m=12:r=0.12",  # even out quiet/loud passages
    "alimiter=limit=0.8:level=0",
])


def convert(src: Path, clean: bool) -> None:
    data = src.read_bytes()
    if not data.startswith(MAGIC):
        raise ValueError("not a supported .cvf file (COWONVF signature missing)")
    body = data[HEADER:]
    body = body[:len(body) // FRAME * FRAME]  # drop an incomplete last frame
    if not body:
        raise ValueError("the file contains no audio data")
    if any(b & 3 != RATE_BITS for b in body[::FRAME]):
        raise ValueError("different recording quality or encoding; not supported yet")

    out = src.with_name(src.stem + (" - cleaned" if clean else "") + ".mp3")
    if out.exists():
        print(f"SKIPPED (already exists): {out}")
        return
    tmp = out.with_name(out.name + ".part")  # never leave a half-written MP3
    audio = ["-af", CLEAN_FILTER, "-b:a", "64k"] if clean else ["-ar", "16000", "-b:a", "48k"]
    try:
        subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "g723_1", "-i", "pipe:0",
             *audio, "-c:a", "libmp3lame", "-f", "mp3", str(tmp)],
            input=body, check=True)
        tmp.rename(out)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"OK: {out} ({len(body) / FRAME * 0.03 / 60:.1f} min)")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Convert .cvf voice recordings to MP3.")
    ap.add_argument("paths", nargs="+", type=Path, help=".cvf file or folder")
    ap.add_argument("--clean", action="store_true", help="reduce noise and even out the volume")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = ap.parse_args()

    failed = 0
    for path in args.paths:
        if path.is_dir():
            files = sorted(p for p in path.iterdir() if p.suffix.lower() == ".cvf")
            if not files:
                print(f"No .cvf files in folder: {path}")
        else:
            files = [path]
        for f in files:
            try:
                convert(f, args.clean)
            except (ValueError, OSError, subprocess.CalledProcessError) as e:
                failed += 1
                print(f"ERROR: {f}: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
