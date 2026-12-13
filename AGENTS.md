# Instructions for coding assistants

This repository converts `.cvf` voice recordings (Samsung SVR-S1330) to MP3. It works on Windows, macOS and Linux.

## Converting files for a user

1. Check that Python 3.10 or newer is available (`python --version`, or `python3 --version` on macOS and Linux).
2. Create a virtual environment outside the user's recordings folder and install the converter into it. Git is not required.

   Windows (PowerShell):

   ```
   python -m venv "$HOME\.cvf-converter"
   & "$HOME\.cvf-converter\Scripts\python.exe" -m pip install https://github.com/ssakkaya/cvf-converter/archive/refs/heads/main.zip
   & "$HOME\.cvf-converter\Scripts\cvf2mp3.exe" "C:\path\to\recordings"
   ```

   macOS and Linux:

   ```
   python3 -m venv ~/.cvf-converter
   ~/.cvf-converter/bin/python -m pip install https://github.com/ssakkaya/cvf-converter/archive/refs/heads/main.zip
   ~/.cvf-converter/bin/cvf2mp3 "/path/to/recordings"
   ```

   If the environment already exists, skip straight to the last command. To update it, run the install command with `--force-reinstall` added after `install`.
3. Pass files or folders. Subfolders are not searched; pass each one that contains recordings.
4. Add `--clean` only if the user asks for noise reduction or more even volume.
5. Report the result for every file. Output lines start with `OK`, `SKIPPED` or `ERROR`; the exit code is 1 if any file failed. If an `OK` line mentions damaged frames replaced with silence, tell the user.

MP3 files are written next to the sources. Do not delete, move or upload the recordings: they may be private.

## Changing the code

Run `python -m unittest -v` before finishing. Never commit real recordings; tests use synthetic data.
