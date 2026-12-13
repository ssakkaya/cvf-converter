# CVF Converter

Convert `.cvf` voice recordings to MP3.

CVF is the recording format used by the **Samsung SVR-S1330 "Voice Pen"** digital voice recorder. Modern media players generally cannot open these files. This tool converts them to standard MP3, with an optional clean-up mode that reduces noise and evens out quiet and loud passages.

Everything runs on your own computer; your recordings are not uploaded anywhere.

## Supported files

- `.cvf` recordings that start with the signature `COWONVF` and use 5.3 kbit/s audio.
- Other recorders that produce files with the same signature may also work, but they have not been tested.
- Recordings made with a different quality setting may be encoded differently. The converter reports an error and skips them instead of producing broken audio.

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

1. Download the source code from the [latest release](https://github.com/ssakkaya/cvf-converter/releases/latest) and extract it.
2. In the extracted folder, run `python -m pip install -r requirements.txt` once.
3. Drop `.cvf` files or a folder onto `Convert to MP3.bat`, or onto `Convert to MP3 (clean).bat` for clean-up.

### With a coding assistant

An assistant that can run commands on your computer can do the installation and conversion for you. Give it this repository's address and the folder, for example:

> Using https://github.com/ssakkaya/cvf-converter, convert the recordings in my Downloads/recordings folder to MP3.

The steps for the assistant are in [AGENTS.md](AGENTS.md).

### Output

The MP3 is written next to the source file; `--clean` adds ` - cleaned` to its name. Source files are never modified and existing MP3 files are never overwritten. Subfolders are not searched.

## CVF file format

No official documentation was found. This description comes from examining one recording.

| Offset | Content |
|---|---|
| 0–6 | `COWONVF` signature |
| 8–11 | `02 1e 00 50`; meaning uncertain (`1e` may be the 30 ms frame length, `50` the 80-byte header size) |
| 80 to end | Raw G.723.1, 5.3 kbit/s, 8 kHz mono, in 20-byte frames of 30 ms each |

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
