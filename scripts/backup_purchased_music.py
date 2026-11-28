#!/usr/bin/env python3

import argparse
import subprocess
from os import _exit as os_exit
from os import sep as os_sep
from pathlib import Path
from time import ctime

# todo)) error handling.

parser: argparse.ArgumentParser = argparse.ArgumentParser()

parser.add_argument(
    "-n", "--dry-run", default=False, action="store_true", help="Run in dry-run mode."
)

args: argparse.Namespace = parser.parse_args()

# ---------

home: Path = Path.home()

source: Path = home / "Music/Music/Media.localized/Music"
local_backup: Path = home / "Music/purchased_backups"

destination_root: Path = (
    home / "library/mobile Documents/com~apple~cloudDocs/_3625/Music"
)
destination: Path = destination_root / "organized"
changed: Path = destination_root / "_changed"

RSYNC_OPTS: list[str] = [
    "--archive",
    "--progress",
    "--verbose",
    "--human-readable",
    "--backup",
    f"--backup-dir={changed}",
    "--exclude=.DS_Store",
]

# ---------


class Color:
    BLACK = "\033[0;30m"
    RED = "\033[0;31m"
    GREEN = "\033[0;32m"
    BROWN = "\033[0;33m"
    BLUE = "\033[0;34m"
    PURPLE = "\033[0;35m"
    CYAN = "\033[0;36m"
    LIGHT_GRAY = "\033[0;37m"
    DARK_GRAY = "\033[1;30m"
    LIGHT_RED = "\033[1;31m"
    LIGHT_GREEN = "\033[1;32m"
    YELLOW = "\033[1;33m"
    LIGHT_BLUE = "\033[1;34m"
    LIGHT_PURPLE = "\033[1;35m"
    LIGHT_CYAN = "\033[1;36m"
    LIGHT_WHITE = "\033[1;37m"
    BOLD = "\033[1m"
    FAINT = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    NEGATIVE = "\033[7m"
    CROSSED = "\033[9m"
    END = "\033[0m"


if args.dry_run:
    RSYNC_OPTS.append("--dry-run")
    print(f"{Color.RED}Running in dry-run mode.{Color.END}\n")


def log(msg: str) -> None:
    print(f"{ctime()} - {msg}\n")


def run_checks(source: Path, destination: Path) -> None:

    if not source.exists():
        log(f"{source} doesn't exist.")
        os_exit(-1)

    fd = ["fd", "-t", "f", "-C", source]
    wc = ["wc", "-l"]

    track_count: int = 0

    with (
        subprocess.Popen(fd, stdout=subprocess.PIPE, text=True) as fd_out,
        subprocess.Popen(
            wc,
            stdin=fd_out.stdout,
            stdout=subprocess.PIPE,
            text=True,
        ) as wc_out,
    ):
        if fd_out.stdout is not None:
            fd_out.stdout.close()
        track_count = int(wc_out.communicate()[0].strip())

    if not track_count:
        log("No tracks to backup.")
        os_exit(0xFF)

    if not destination.exists():
        destination.mkdir(exist_ok=True, parents=True)
        log(f"Created {destination}.")


def copy_tracks(source: Path, destination: Path) -> int:

    run_checks(source=source, destination=destination)

    log(f"Copying tracks from {source} to {destination}")

    str_source = str(source).rstrip(os_sep) + os_sep

    rsync_proc: subprocess.CompletedProcess = subprocess.run(
        ["rsync", *RSYNC_OPTS, str_source, destination], check=False
    )

    return rsync_proc.returncode


if __name__ == "__main__":
    copy_tracks(source=source, destination=local_backup)
    print(f"\n{'-' * 100}\n")
    copy_tracks(source=local_backup, destination=destination)
