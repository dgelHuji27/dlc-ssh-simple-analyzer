# DeepLabCut Video Analysis Launcher

A small tool that analyzes every video in one folder with a DeepLabCut project.

## Files in this folder

- `run_dlc.bat` – starts Conda and runs the Python script
- `run_dlc.py` – the script itself
- `config.json` – your settings (created by you, kept out of the repository)
- `dlc_run_log.txt` – created automatically, holds the analysis output

## How to run

1. Edit `config.json`
2. Run `run_dlc.bat` (no arguments needed)
3. The script checks your settings, prints the list of videos, then the analysis continues **in the background** — you can close the SSH session, it keeps running
4. Check `dlc_run_log.txt` for progress and results

The results themselves (`.h5` data, `.csv` files, plots, overlay videos) are written by DeepLabCut **next to the videos** in your video folder, not in this script folder.

## Setup on a new machine

`run_dlc.bat` has an `EDIT THESE` section at the top: make sure `CONDA_BAT` points to your conda installation and `ENV_NAME` is the name of the environment that has DeepLabCut installed.

## config.json

`config.json` is not included in the repository. Create it next to `run_dlc.py` using this template:

```json
{
  "project": "D:/DLC/my_project/config.yaml",
  "folder": "D:/videos",
  "output": ["csv", "plots", "overlay"]
}
```

- `project` – path to your DeepLabCut `config.yaml`
- `folder` – the folder with the videos. Only videos lying **directly inside it** are analyzed (no subfolders). Supported formats: `.avi`, `.mp4`, `.mov`
- `output` – which extra results to save, as a checklist:
  - `"csv"` – results also saved as `.csv` (the standard `.h5` is always saved)
  - `"plots"` – trajectory graphs
  - `"overlay"` – a copy of each video with the tracked points drawn on it
  - an empty list `[]` means bare mode: only the standard `.h5`

Tip: write paths with **forward slashes** (`D:/videos`) as in the example above. Backslashes in JSON must be doubled (`D:\\videos`), which is easy to get wrong.

## Flags (alternative to config.json)

Flags and `config.json` cannot be combined. If `config.json` exists next to the script, any flag is rejected with an error — use one or the other.

```
run_dlc.bat --project D:\DLC\my_project\config.yaml --folder D:\videos --csv --plots --overlay
```

- `--project` – path to the DLC `config.yaml` (required when using flags)
- `--folder` – folder with the videos (required when using flags)
- `--csv` – also save results as `.csv`
- `--plots` – also save trajectory graphs
- `--overlay` – also save videos with overlaid points

## Network drives over SSH

If your videos are on a mapped drive like `Z:`, that drive may not be available in an SSH session. If so, use the UNC path instead in `config.json`:

```
\\server\share\videos
```

If needed, map the drive before running:

```
net use Z: \\server\share /user:USERNAME PASSWORD
```

## License

GPL-3.0 — see the `LICENSE` file.
