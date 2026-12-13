# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-13

### Added

- The Windows drag-and-drop launchers set themselves up on first use and show a hint when double-clicked.

### Changed

- A few damaged frames are replaced with silence and reported. Previously a single one caused the whole recording to be rejected.
- The MP3 gets the modification date of the recording.

### Fixed

- The documented update command did not install new code unless the version number had changed.
- Hidden files such as `._name.cvf`, which macOS creates, are no longer reported as errors when converting a folder.
- Quoted folder paths ending in a backslash work in Windows PowerShell 5.1 and Command Prompt.
- FFmpeg failures give a short error message.

## [1.0.0] - 2026-12-13

### Added

- Conversion of `.cvf` recordings from the Samsung SVR-S1330 "Voice Pen" (5.3 kbit/s G.723.1) to MP3.
- Batch conversion of a whole folder.
- `--clean` option that reduces noise and evens out quiet and loud passages.
- `cvf2mp3` command, installable on Windows, macOS and Linux.
- Drag-and-drop launchers for Windows.
- `AGENTS.md` with steps for coding assistants.
- Error messages for unsupported or empty files, which are skipped.
- Description of the CVF file format.

[1.0.1]: https://github.com/ssakkaya/cvf-converter/releases/tag/v1.0.1
[1.0.0]: https://github.com/ssakkaya/cvf-converter/releases/tag/v1.0.0
