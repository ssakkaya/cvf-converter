# CVF Converter

[![Tests](https://github.com/ssakkaya/cvf-converter/actions/workflows/test.yml/badge.svg)](https://github.com/ssakkaya/cvf-converter/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/ssakkaya/cvf-converter)](https://github.com/ssakkaya/cvf-converter/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Convert `.cvf` voice recordings from the Samsung SVR-S1330 "Voice Pen" to MP3 on Windows, macOS and Linux.

CVF is the recording format used by the **Samsung SVR-S1330 "Voice Pen"** digital voice recorder. Modern media players generally cannot open these files. This tool converts them to standard MP3, with an optional clean-up mode that reduces noise and evens out quiet and loud passages.

[<img src="https://i.ytimg.com/vi/YN1hAnF7dUI/maxresdefault.jpg" alt="Video: how to convert Samsung Voice Pen .cvf files to MP3" width="560">](https://youtu.be/YN1hAnF7dUI)

[Watch the 85-second walkthrough on YouTube](https://youtu.be/YN1hAnF7dUI) (English narration, English and Turkish subtitles).

**Features**

- Converts single files or a whole folder at once
- Optional `--clean` mode for noisy or uneven recordings
- Works offline after installation; your recordings are not uploaded anywhere
- Never changes the original recordings or overwrites an existing MP3
- Reports unsupported files instead of producing broken audio
- Replaces a few damaged spots with silence instead of giving up on the recording

**Contents:** [Supported files](#supported-files) · [Installation](#installation) · [Usage](#usage) · [Clean-up mode](#clean-up-mode) · [Troubleshooting](#troubleshooting) · [FAQ](#faq) · [CVF file format](#cvf-file-format) · [Limitations](#limitations)

## Supported files

- `.cvf` recordings that start with the signature `COWONVF` and use 5.3 kbit/s audio.
- Other recorders that produce files with the same signature may also work, but they have not been tested.
- Recordings made with a different quality setting may be encoded differently. The converter reports an error and skips them, as it does with badly damaged files.

Copy the recordings from the recorder to your computer first. The converter works with files and does not connect to the recorder.

To check a file yourself, open it in a text or hex editor: a supported file begins with the letters `COWONVF`. Other programs also use the `.cvf` extension for unrelated files, which this tool cannot convert.

## Installation

Works on Windows, macOS and Linux with [Python](https://www.python.org/downloads/) 3.10 or newer. On Windows, tick **Add python.exe to PATH** in the Python installer. FFmpeg comes with the converter on common platforms, so you do not need to install it separately.

**Windows** (PowerShell):

```powershell
python -m venv "$HOME\.cvf-converter"
& "$HOME\.cvf-converter\Scripts\python.exe" -m pip install https://github.com/ssakkaya/cvf-converter/archive/refs/heads/main.zip
```

**macOS and Linux** (Terminal):

```sh
python3 -m venv ~/.cvf-converter
~/.cvf-converter/bin/python -m pip install https://github.com/ssakkaya/cvf-converter/archive/refs/heads/main.zip
```

## Usage

Give it one or more files or folders. Add `--clean` to reduce noise and even out the volume.

**Windows** (PowerShell):

```powershell
& "$HOME\.cvf-converter\Scripts\cvf2mp3.exe" "C:\path\to\recordings"
& "$HOME\.cvf-converter\Scripts\cvf2mp3.exe" --clean "C:\path\to\recording.cvf"
```

**macOS and Linux** (Terminal):

```sh
~/.cvf-converter/bin/cvf2mp3 "/path/to/recordings"
~/.cvf-converter/bin/cvf2mp3 --clean "/path/to/recording.cvf"
```

On a Mac you can type the command followed by a space, then drag the file or folder into the Terminal window to fill in its path.

### Windows: drag and drop

This does not need the installation commands above.

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer.
2. Download the source code from the [latest release](https://github.com/ssakkaya/cvf-converter/releases/latest) and extract it.
3. Drop `.cvf` files or a folder onto `Convert to MP3.bat`, or onto `Convert to MP3 (clean).bat` for clean-up.

The first time, it sets itself up in the `.cvf-converter` folder in your home folder. This takes about a minute and needs an internet connection.

### With a coding assistant

An assistant that can run commands on your computer can do the installation and conversion for you. Give it this repository's address and the folder, for example:

> Using https://github.com/ssakkaya/cvf-converter, convert the recordings in my Downloads/recordings folder to MP3.

The steps for the assistant are in [AGENTS.md](AGENTS.md).

### Output

The MP3 is written next to the source file:

| Command | Input | Output | MP3 settings |
|---|---|---|---|
| `cvf2mp3` | `meeting.cvf` | `meeting.mp3` | 48 kbit/s, 16 kHz mono |
| `cvf2mp3 --clean` | `meeting.cvf` | `meeting - cleaned.mp3` | 64 kbit/s, 16 kHz mono |

One line is printed per file:

```
OK: meeting.mp3 (76.0 min)
OK: lecture.mp3 (12.0 min, 3 damaged frame(s) replaced with silence)
SKIPPED (already exists): interview.mp3
ERROR: notes.cvf: different recording quality or encoding; not supported yet
```

Each damaged frame is 30 ms of audio. The real output shows full paths when you pass a full path. The exit code is 1 if any file failed. Subfolders are not searched; pass each folder that contains recordings.

### Updating and removing

To update, run the `pip install` command from [Installation](#installation) again with `--force-reinstall` added after `install`. To remove the converter, delete the `.cvf-converter` folder in your home folder.

## Clean-up mode

`--clean` applies these steps, in order:

1. Removes low rumble below about 120 Hz
2. Reduces constant background hiss
3. Lowers muddy frequencies and lifts those important for speech clarity
4. Evens out quiet and loud passages
5. Limits peaks to avoid distortion

Results depend on the recording. Clean-up creates a separate file, so you can run both modes and keep the version that sounds better.

## Troubleshooting

| Problem | What to do |
|---|---|
| `python` is not recognized (Windows) | Reinstall Python with **Add python.exe to PATH** ticked, then open a new PowerShell window. |
| Installation reports that a different Python version is required | Run `python --version` (`python3 --version` on a Mac). Install Python 3.10 or newer, delete the `.cvf-converter` folder and install again. |
| `not a supported .cvf file (COWONVF signature missing)` | The file comes from another program or is damaged. |
| `different recording quality or encoding; not supported yet` | The recording does not use 5.3 kbit/s audio, or it is damaged. See [below](#a-file-does-not-convert). |
| `FFmpeg could not create the MP3` | The line above it gives the cause. Often the folder cannot be written to or the disk is full. |
| A file with `&` or `^` in its name or folder fails when dropped (Windows) | Rename it, or use the command line with the path in quotes. |
| `Python 3.10 or newer was not found` (Windows drag and drop) | Install Python, then drop the files again. |
| `Setup failed` (Windows drag and drop) | Check the internet connection, then drop the files again. |
| `the file contains no audio data` | The file has a header but no recording in it. |
| `SKIPPED (already exists)` | Move, rename or delete the existing MP3, then run the command again. |
| `No .cvf files in folder` | The recordings may be in a subfolder; pass that folder instead. |

## FAQ

**Why can't my media player open the file?**
The audio uses G.723.1, a speech codec made for low-bandwidth telephony, behind a proprietary header that players do not recognize.

**Why is the MP3 larger than the CVF?**
CVF stores speech at only 5.3 kbit/s. MP3 needs a higher bitrate to avoid losing more quality. As an example, a 76-minute recording grows from 3 MB to about 27 MB, or 36 MB with `--clean`.

**Can it recover the recording date?**
No. In the recording examined, the header contained no date, title or other details. Check the file's name and modification date instead. The MP3 gets the same modification date as the recording.

**Can I get WAV instead of MP3?**
Not with this tool. If you have FFmpeg installed, this works on macOS and Linux for supported files:

```sh
tail -c +81 recording.cvf | ffmpeg -f g723_1 -i - recording.wav
```

## CVF file format

No official documentation was found. This description comes from examining one recording.

| Offset | Content |
|---|---|
| 0–6 | `COWONVF` signature |
| 8–11 | `02 1e 00 50`; meaning uncertain (`1e` may be the 30 ms frame length, `50` the 80-byte header size) |
| 7, 12–79 | Zero in the recording examined |
| 80 to end | Raw G.723.1, 5.3 kbit/s, 8 kHz mono, in 20-byte frames of 30 ms each |

The lowest two bits of each frame's first byte give the G.723.1 frame type; `01` means 5.3 kbit/s. The converter checks every frame before it starts. It replaces frames of any other type with silence, and rejects the file if they make up more than a quarter of it.

Duration in seconds = (file size − 80) / 20 × 0.03

## Limitations

- Verified with a single 76-minute recording.
- The audio is sampled at 8 kHz, so it contains nothing above 4 kHz. Clean-up aims to make speech easier to follow; it cannot restore lost detail.
- The clean-up settings were tuned on one recording. To adjust them, edit `CLEAN_FILTER` in `cvf2mp3.py`.

## A file does not convert?

Please [open an issue](https://github.com/ssakkaya/cvf-converter/issues/new/choose) with the recorder model, its quality setting and the error message. Issues are public, so do not attach private recordings; a few seconds of test audio is enough.

## Development

Clone the repository, then run:

```
python -m pip install -r requirements.txt
python -m unittest -v
```

Changes are listed in the [changelog](CHANGELOG.md).

## License

[MIT](LICENSE)

Not affiliated with or endorsed by Samsung or COWON. Product names are trademarks of their respective owners.
