import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
LOG_PATH = SCRIPT_DIR / "dlc_run_log.txt"

VIDEO_EXTS = {".avi", ".mp4", ".mov"}
OUTPUT_OPTIONS = ("csv", "plots", "overlay")


def die(msg):
    print(f"ERROR: {msg}")
    sys.exit(1)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run DeepLabCut analysis on all videos in one folder, or on a list of files."
    )
    parser.add_argument("--config", help="Path to a config JSON file (instead of config.json next to the script)")
    parser.add_argument("--project", help="Path to the DLC project config.yaml")
    parser.add_argument("--folder", help="Folder containing the videos")
    parser.add_argument("--csv", action="store_true", help="Also save results as .csv")
    parser.add_argument("--plots", action="store_true", help="Also save trajectory graphs")
    parser.add_argument("--overlay", action="store_true", help="Also save videos with overlaid points")
    parser.add_argument("--run", action="store_true", help=argparse.SUPPRESS)  # internal flag
    return parser.parse_args()


def find_videos(folder):
    folder = Path(folder)
    if not folder.exists():
        die(f"Video folder does not exist: {folder}")
    if not folder.is_dir():
        die(f"Not a folder: {folder}")

    videos = sorted(
        str(p) for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS
    )
    if not videos:
        die(f"No videos ({', '.join(sorted(VIDEO_EXTS))}) found directly inside: {folder}")
    return videos


def resolve_file_list(files, source):
    if not isinstance(files, list):
        die(f'"files" in {source} must be a list of video paths')
    videos = []
    for f in files:
        p = Path(f)
        if not p.is_file():
            die(f"Video file not found: {f}")
        if p.suffix.lower() not in VIDEO_EXTS:
            die(f"Unsupported video format: {f} (supported: {', '.join(sorted(VIDEO_EXTS))})")
        videos.append(str(p))
    if not videos:
        die(f'"files" in {source} is empty')
    return videos


def resolve_from_config(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        die(
            f"{path} is not valid JSON: {e}. "
            'Tip: write paths with forward slashes, like "D:/videos".'
        )
    except OSError as e:
        die(f"Could not read config file: {e}")

    project = cfg.get("project")
    folder = cfg.get("folder")
    files = cfg.get("files")
    outputs = cfg.get("output", [])

    if not project:
        die(f'{path} is missing "project"')
    if bool(folder) == bool(files):
        die(f'{path} needs exactly one of "folder" or "files"')
    if not isinstance(outputs, list):
        die(f'"output" in {path} must be a list, for example ["csv", "plots"]')
    for o in outputs:
        if o not in OUTPUT_OPTIONS:
            die(f'Unknown output option "{o}". Valid options: {", ".join(OUTPUT_OPTIONS)}.')

    outputs = [o for o in OUTPUT_OPTIONS if o in outputs]
    videos = find_videos(folder) if folder else resolve_file_list(files, path)
    return project, videos, outputs


def resolve_videos(args):
    """Return (project, videos, outputs), with friendly errors for anything wrong."""
    flags_used = any([args.project, args.folder, args.csv, args.plots, args.overlay])

    if args.config:
        if flags_used:
            die("--config cannot be combined with the other flags")
        project, videos, outputs = resolve_from_config(args.config)

    elif flags_used:
        if CONFIG_PATH.exists():
            die(
                "config.json exists next to the script, so flags are not allowed. "
                "Edit config.json or remove the flags."
            )
        if not args.project:
            die("--project is required when using flags")
        if not args.folder:
            die("--folder is required when using flags")
        outputs = [
            o for o, on in zip(OUTPUT_OPTIONS, (args.csv, args.plots, args.overlay)) if on
        ]
        videos = find_videos(args.folder)
        project = args.project

    else:
        if not CONFIG_PATH.exists():
            die(
                "No flags given and no config.json found next to the script. "
                "Edit config.json, pass --config <file>, or pass --project and --folder."
            )
        project, videos, outputs = resolve_from_config(CONFIG_PATH)

    if not Path(project).is_file():
        die(f"Project config file not found: {project}")
    return project, videos, outputs


def launch_background():
    """Start the analysis detached from this terminal, logging to LOG_PATH.

    Detaching means the run keeps going even if the SSH session is closed.
    """
    cmd = [sys.executable, str(Path(__file__).resolve())] + sys.argv[1:] + ["--run"]
    creationflags = 0
    if os.name == "nt":
        creationflags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    with open(LOG_PATH, "w", encoding="utf-8") as log:
        subprocess.Popen(
            cmd,
            stdout=log,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            creationflags=creationflags,
            cwd=str(SCRIPT_DIR),
        )


def run_analysis(project, videos, outputs):
    import deeplabcut  # imported here so the validation phase stays fast

    deeplabcut.analyze_videos(project, videos, save_as_csv=("csv" in outputs))

    if "plots" in outputs:
        deeplabcut.plot_trajectories(project, videos)
    if "overlay" in outputs:
        deeplabcut.create_labeled_video(project, videos)


def run_in_background(args):
    """Background phase: launched detached by a foreground run. Output goes to the log."""
    project, videos, outputs = resolve_videos(args)

    print(f"Started: {datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Using project: {project}")
    print(f"Output options: {', '.join(outputs) if outputs else 'none (h5 only)'}")
    print(f"Videos to process ({len(videos)}):")
    for v in videos:
        print(f"  {v}")
    print()

    run_analysis(project, videos, outputs)
    print()
    print(f"Finished: {datetime.now():%Y-%m-%d %H:%M:%S}")


def main():
    args = parse_args()

    # Make an explicitly passed config path absolute, so the detached
    # background run finds it regardless of its working directory.
    if args.config:
        args.config = str(Path(args.config).resolve())

    if args.run:
        run_in_background(args)
        return

    # Foreground phase: validate everything, then hand off to a detached run.
    project, videos, outputs = resolve_videos(args)

    print(f"Using project: {project}")
    print(f"Output options: {', '.join(outputs) if outputs else 'none (h5 only)'}")
    print(f"Videos to process ({len(videos)}):")
    for v in videos:
        print(f"  {v}")

    launch_background()
    print()
    print("Analysis is now running in the background and survives an SSH disconnect.")
    print(f"Progress and results are written to: {LOG_PATH}")


if __name__ == "__main__":
    main()
