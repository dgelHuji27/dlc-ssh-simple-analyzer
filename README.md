# DeepLabCut Video Analysis Launcher

A small tool that analyzes every video in one folder — or a specific list of files — with a DeepLabCut project. The analysis runs in your terminal with live output, and everything is also saved to a log file.

## Files in this folder

- `run_dlc.bat` – starts Conda and runs the Python script
- `run_dlc.py` – the script itself
- `stop_dlc.bat` – failsafe: kills a running analysis (e.g. from a second SSH session)
- `config.json` – your settings (created by you, kept out of the repository)
- `config.sample-folder.json` – template for analyzing a whole folder
- `config.sample-files.json` – template for analyzing specific files
- `dlc_run_log.txt` – created automatically, backup copy of all output

## How to run

1. Edit `config.json`
2. Run `run_dlc.bat` (no arguments needed)
3. The script checks your settings, prints the list of videos, then the analysis **runs in this session** — you see the DeepLabCut progress bars and log lines live in the terminal
4. When it finishes, the prompt returns

Keep this session open while the analysis runs. Closing it (or a network drop) stops the analysis — you can use a **second SSH connection** for anything else in the meantime. A backup copy of everything the analysis prints is written to `dlc_run_log.txt` as it runs.

The results themselves (`.h5` data, `.csv` files, plots, overlay videos) are written by DeepLabCut **next to the videos** in your video folder, not in this script folder.

## Stopping the analysis

- `Ctrl+C` in the session that runs it, or
- `stop_dlc.bat` from any other session

## Setup on a new machine

- `run_dlc.bat` has an `EDIT THESE` section at the top: make sure `CONDA_BAT` points to your conda installation and `ENV_NAME` is the name of the environment that has DeepLabCut installed
- If the videos are on a network drive that is not mapped in your SSH session, uncomment and fill in the `MAP A DRIVE` lines at the top of `run_dlc.bat`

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

Tip: write paths with **forward slashes** (`D:/videos`, `Z:/videos` or `//server/share/videos`) as in the examples above. Backslashes in JSON must be doubled (`D:\\videos`), which is easy to get wrong.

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

If your videos are on a mapped drive like `Z:`, that drive may not be available in an SSH session — mapped drives belong to the session that created them. Two options:

- Map the drive at the start of the session, either by hand or via the `MAP A DRIVE` lines at the top of `run_dlc.bat`:
  ```
  net use Z: \\server\share /user:USERNAME PASSWORD
  ```
- Or use the UNC path directly in `config.json` (`//server/share/videos`) — no drive letter needed.

To map the drive permanently for **interactive** logons (so Windows reconnects it every time you log in), add `/persistent:yes`:

```
net use Z: \\server\share /user:USERNAME PASSWORD /persistent:yes
```

Real credentials belong only in your local `run_dlc.bat` — never commit them.

## License

GPL-3.0 — see the `LICENSE` file.
