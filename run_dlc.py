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
        description="Run DeepLabCut analysis on all videos in one folder."
    )
    parser.add_argument("--project", help="Path to the DLC project config.yaml")
    parser.add_argument("--folder", help="Folder containing the videos")
    parser.add_argument("--csv", action="store_true", help="Also save results as .csv")
    parser.add_argument("--plots", action="store_true", help="Also save trajectory graphs")
    parser.add_argument("--overlay", action="store_true", help="Also save videos with overlaid points")
    parser.add_argument("--run", action="store_true", help=argparse.SUPPRESS)  # internal flag
    return parser.parse_args()


def resolve_settings(args):
    """Return (project, folder, outputs) from the flags or config.json.

    The two cannot be combined: if config.json exists next to the script,
    flags are rejected, and vice versa.
    """
    flags_used = any([args.project, args.folder, args.csv, args.plots, args.overlay])

    if flags_used:
        if CONFIG_PATH.exists():
            die(
                f"{CONFIG_PATH.name} exists next to the script, so flags are not allowed. "
                f"Edit {CONFIG_PATH.name} or remove the flags."
            )
        if not args.project:
            die("--project is required when using flags")
        if not args.folder:
            die("--folder is required when using flags")
        outputs = [
            o for o, on in zip(OUTPUT_OPTIONS, (args.csv, args.plots, args.overlay)) if on
        ]
        return args.project, args.folder, outputs

    if not CONFIG_PATH.exists():
        die(
            f"No flags given and no {CONFIG_PATH.name} found next to the script. "
            f"Edit {CONFIG_PATH.name} or pass --project and --folder."
        )

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        die(
            f"{CONFIG_PATH.name} is not valid JSON: {e}. "
            'Tip: write paths with forward slashes, like "Z:/Daniel/videos".'
        )
    except OSError as e:
        die(f"Could not read {CONFIG_PATH.name}: {e}")

    project = cfg.get("project")
    folder = cfg.get("folder")
    outputs = cfg.get("output", [])

    if not project:
        die(f'{CONFIG_PATH.name} is missing "project"')
    if not folder:
        die(f'{CONFIG_PATH.name} is missing "folder"')
    if not isinstance(outputs, list):
        die(f'"output" in {CONFIG_PATH.name} must be a list, for example ["csv", "plots"]')
    for o in outputs:
        if o not in OUTPUT_OPTIONS:
            die(f'Unknown output option "{o}". Valid options: {", ".join(OUTPUT_OPTIONS)}.')

    outputs = [o for o in OUTPUT_OPTIONS if o in outputs]
    return project, folder, outputs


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


def resolve_videos(args):
    project, folder, outputs = resolve_settings(args)

    if not Path(project).is_file():
        die(f"Project config file not found: {project}")

    videos = find_videos(folder)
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
