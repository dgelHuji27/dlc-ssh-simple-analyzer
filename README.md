# DeepLabCut Video Analysis Launcher

A small tool that analyzes every video in one folder — or a specific list of files — with a DeepLabCut project.

## Files in this folder

- `run_dlc.bat` – starts Conda and runs the Python script
- `run_dlc.py` – the script itself
- `config.json` – your settings (created by you, kept out of the repository)
- `config.sample-folder.json` – template for analyzing a whole folder
- `config.sample-files.json` – template for analyzing specific files
- `dlc_run_log.txt` – created automatically, holds the analysis output

## How to run

1. Copy one of the sample configs, rename it to `config.json`, and edit it
2. Run `run_dlc.bat` (no arguments needed)
3. The script checks your settings, prints the list of videos, then the analysis continues **in the background** — you can close the SSH session, it keeps running
4. Check `dlc_run_log.txt` for progress and results

To run with a specific config file without renaming anything:

```
run_dlc.bat --config config.sample-files.json
```

The results themselves (`.h5` data, `.csv` files, plots, overlay videos) are written by DeepLabCut **next to the videos** in your video folder, not in this script folder.

## Watching the progress

All DeepLabCut output (progress bars, log lines) is written to `dlc_run_log.txt` as the analysis runs. To watch it live from an SSH cmd session:

```
powershell -NoProfile Get-Content dlc_run_log.txt -Wait -Tail 20
```

This streams the last lines of the log and shows new lines as they appear, like a live console. Press `Ctrl+C` to stop watching — only the viewer stops, the analysis keeps running in the background either way.

For a one-off check of where the analysis is, simply:

```
type dlc_run_log.txt
```

## Setup on a new machine

`run_dlc.bat` has an `EDIT THESE` section at the top: make sure `CONDA_BAT` points to your conda installation and `ENV_NAME` is the name of the environment that has DeepLabCut installed.

## config.json

`config.json` is not included in the repository. Create it next to `run_dlc.py` from one of the samples, or use the `--config` flag to point at any config file.

Analyze a whole folder (only videos lying **directly inside it** are analyzed, no subfolders):

```json
{
  "project": "D:/DLC/my_project/config.yaml",
  "folder": "D:/videos",
  "output": ["csv", "plots", "overlay"]
}
```

Analyze specific files:

```json
{
  "project": "D:/DLC/my_project/config.yaml",
  "files": ["D:/videos/video1.avi", "D:/videos/video2.mp4"],
  "output": []
}
```

- `project` – path to your DeepLabCut `config.yaml`
- `folder` **or** `files` – where the videos come from; set exactly one of the two:
  - `folder` – all supported videos directly inside it (`.avi`, `.mp4`, `.mov`)
  - `files` – a list of full paths to specific videos
- `output` – which extra results to save, as a checklist:
  - `"csv"` – results also saved as `.csv` (the standard `.h5` is always saved)
  - `"plots"` – trajectory graphs
  - `"overlay"` – a copy of each video with the tracked points drawn on it
  - an empty list `[]` means bare mode: only the standard `.h5`

Tip: write paths with **forward slashes** (`D:/videos`) as in the examples above. Backslashes in JSON must be doubled (`D:\\videos`), which is easy to get wrong.

## Flags (alternative to config.json)

Flags and `config.json` cannot be combined. If `config.json` exists next to the script, any flag other than `--config` is rejected with an error — use one or the other.

```
run_dlc.bat --project D:\DLC\my_project\config.yaml --folder D:\videos --csv --plots --overlay
```

- `--project` – path to the DLC `config.yaml` (required when using flags)
- `--folder` – folder with the videos (required when using flags)
- `--csv` – also save results as `.csv`
- `--plots` – also save trajectory graphs
- `--overlay` – also save videos with overlaid points
- `--config <file>` – run with a specific config file instead of the `config.json` next to the script; cannot be combined with the other flags

## Network drives over SSH

If your videos are on a mapped drive like `Z:`, that drive may not be available in an SSH session. If so, use the UNC path instead in `config.json`:

```
\\server\share\videos
```

To map the drive before running:

```
net use Z: \\server\share /user:USERNAME PASSWORD
```

To map it permanently, so Windows reconnects it automatically at every logon, add `/persistent:yes`:

```
net use Z: \\server\share /user:USERNAME PASSWORD /persistent:yes
```

`run_dlc.bat` also contains a commented-out `MAP A DRIVE` template at the top: remove the `REM ` prefix, fill in your share, password and user, and the drive is mapped automatically at the start of every run. Keep real credentials only in your local copy of the bat file — never commit them.

## License

GPL-3.0 — see the `LICENSE` file.
