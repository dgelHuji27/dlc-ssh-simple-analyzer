# DeepLabCut Video Analysis Launcher

A small tool that analyzes every video in one folder — or a specific list of files — with a DeepLabCut project. The analysis runs as a **scheduled task**, so it survives an SSH disconnect and even a logoff.

## Files in this folder

- `run_dlc.bat` – starts Conda, validates your settings, and triggers the analysis
- `run_dlc.py` – the script itself
- `stop_dlc.bat` – failsafe: kills a running analysis
- `config.json` – your settings (created by you, kept out of the repository)
- `config.sample-folder.json` – template for analyzing a whole folder
- `config.sample-files.json` – template for analyzing specific files
- `dlc_run_log.txt` – created automatically, holds the analysis output

## How to run

1. Edit `config.json`
2. Run `run_dlc.bat` (no arguments needed)
3. The script checks your settings and prints the list of videos, then tells the Windows Task Scheduler to start the analysis — you can close the SSH session immediately, it keeps running
4. Check `dlc_run_log.txt` for progress and results
5. To stop a running analysis: `stop_dlc.bat`

The results themselves (`.h5` data, `.csv` files, plots, overlay videos) are written by DeepLabCut **next to the videos** in your video folder, not in this script folder.

## Set up the scheduled task (ONE TIME, per machine)

**Why this is needed:** when an SSH session closes, the Windows SSH server tears down that session completely — any process started inside it dies too. A scheduled task is different: the Task Scheduler service starts it in **its own logon session**, which the SSH server cannot touch.

Create the task once (run this in a command prompt on the analysis machine, with your real values — the command is long; copy it as a single line):

```
schtasks /create /f /tn DLC_Analysis /sc once /st 00:00 /ru COMPUTERNAME\USERNAME /rp WINDOWS_PASSWORD /tr "cmd /c net use \\server\share /user:SHARE_USER SHARE_PASSWORD /persistent:no >nul 2>&1 && cd /d C:\path\to\daniel_ssh_script && C:\ProgramData\Anaconda3\envs\deeplabcut\python.exe run_dlc.py --run > dlc_run_log.txt 2>&1"
```

What every part means:

- `/create` – create a new scheduled task
- `/f` – force: silently overwrite if a task with the same name already exists
- `/tn DLC_Analysis` – the task **n**ame. Must be exactly this: `run_dlc.py` looks up this name when triggering
- `/sc once /st 00:00` – schedule type and start time. Both are placeholders that schtasks requires; the bat always starts the task manually, so the date never matters. Ignore any "start time is in the past" warning
- `/ru COMPUTERNAME\USERNAME` – the **Windows account** the analysis runs under. `COMPUTERNAME` is the machine's name (run `hostname` to see it); `USERNAME` is your Windows login user
- `/rp WINDOWS_PASSWORD` – the password of that Windows account. Windows stores it inside the Task Scheduler; it is never written to any file of this project. It lets the task run whether you are logged on or not
- `/tr "cmd /c ..."` – the **command the task executes** when triggered, piece by piece:
  - `net use \\server\share /user:SHARE_USER SHARE_PASSWORD /persistent:no >nul 2>&1` – caches the **network share credentials** in the task's session, so the UNC paths in `config.json` work. Note this is the share's user/password — a **different credential pair** from `/ru`/`/rp`
  - `cd /d C:\path\to\daniel_ssh_script` – the folder where this project lives (adjust to your machine; avoid spaces in the path, they complicate the quoting)
  - `C:\ProgramData\Anaconda3\envs\deeplabcut\python.exe run_dlc.py --run` – the analysis phase of the script, run with the conda env's python (adjust if your Anaconda lives elsewhere)
  - `> dlc_run_log.txt 2>&1` – all output (progress bars, DLC logs) goes to the log file, overwriting the previous run

Everything you type in this command (passwords, server names) stays on the machine — none of it goes into any committed file.

After creating the task, test the full chain once with a short video: run `run_dlc.bat`, close the SSH session immediately, reconnect, and check that `dlc_run_log.txt` keeps growing.

## How a run works

```
run_dlc.bat (your SSH session, ~2 seconds)     Task Scheduler service
──────────────────────────────────────         ────────────────────────
1. activate conda env
2. validate config.json (paths, videos)
3. print the video list
4. save what to run  ── launch_state.json
5. schtasks /run /tn DLC_Analysis  ─────────►  starts the task in its own
6. done - disconnect whenever                     logon session
                                                 ──► reads launch_state.json
                                                 ──► runs DeepLabCut
                                                 ──► writes dlc_run_log.txt
```

Because what to analyze is saved in `launch_state.json` before triggering, flags and `--config` work as usual — the task always runs exactly what was validated in step 2.

## Stopping the analysis

```
stop_dlc.bat
```

Kills the analysis (the python process running `run_dlc.py`) and everything it started. The scheduled task itself stays registered — the next `run_dlc.bat` simply triggers it again.

## config.json

`config.json` is not included in the repository. Create it next to `run_dlc.py` from one of the samples, or use the `--config` flag to point at any config file.

Analyze a whole folder (only videos lying **directly inside it** are analyzed, no subfolders):

```json
{
  "project": "//server/share/config.yaml",
  "folder": "//server/share/videos",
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

Tips:
- write paths with **forward slashes** (`D:/videos` or `//server/share/videos`) — backslashes in JSON must be doubled (`D:\\videos`), which is easy to get wrong
- if the videos are on a network share, use the **UNC path** (`//server/share/videos`), not a mapped drive letter — the task's session has no drive letters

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

## Setup on a new machine

- `run_dlc.bat` has an `EDIT THESE` section at the top: make sure `CONDA_BAT` points to your conda installation and `ENV_NAME` is the name of the environment that has DeepLabCut installed
- Create the scheduled task (see "Set up the scheduled task" above)
- If the videos are on a network share, uncomment and fill in the `MAP THE NETWORK SHARE` lines at the top of `run_dlc.bat` so the SSH session can read the video folder, and keep the matching `net use` line inside the task command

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

## Network drives over SSH

Mapped drive letters (like `Z:`) live and die with the logon session that created them, so they are unreliable over SSH and unavailable in the scheduled task's session. Prefer UNC paths (`//server/share/videos`) in `config.json` combined with a credential-caching `net use`:

- in `run_dlc.bat` (covers the SSH session that validates the videos):
  ```
  net use \\server\share /user:USERNAME PASSWORD /persistent:no
  ```
- in the scheduled task's command (covers the analysis itself) — already part of the task setup above

Real credentials belong only in your local `run_dlc.bat` and in the task you create with `schtasks` — never commit them.

## License

GPL-3.0 — see the `LICENSE` file.
