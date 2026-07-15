"""
Spicetify auto-updater daemon.

Watches for Spotify to open, runs `spicetify update`, and only if a new version
was downloaded: kills Spotify, runs `spicetify apply`, then relaunches it.
If spicetify is already up to date, Spotify is left running untouched.
"""

import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

LOG_FILE = Path.home() / "Library/Logs/spicetify_updater.log"
POLL_INTERVAL = 2

SPICETIFY_BIN = ""

SUBPROCESS_ENV = {
    "PATH": os.pathsep.join(
        [
            str(Path.home() / ".spicetify"),
            "/opt/homebrew/bin",
            "/usr/local/bin",
            "/usr/bin",
            "/bin",
            "/usr/sbin",
            "/sbin",
        ]
    ),
    "HOME": str(Path.home()),
}


def resolve_spicetify_bin() -> str | None:
    if SPICETIFY_BIN:
        return SPICETIFY_BIN if Path(SPICETIFY_BIN).exists() else None

    candidates = [
        Path.home() / ".spicetify" / "spicetify",  # native install (spicetify.app)
        Path("/opt/homebrew/bin/spicetify"),        # Homebrew (Apple Silicon)
        Path("/usr/local/bin/spicetify"),           # Homebrew (Intel)
        Path.home() / "spicetify-cli" / "spicetify",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)

    found = shutil.which("spicetify", path=SUBPROCESS_ENV["PATH"])
    return found


def _configure_logging() -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    logging.getLogger().addHandler(logging.StreamHandler(sys.stdout))


def spotify_pid() -> int | None:
    result = subprocess.run(
        ["pgrep", "-x", "Spotify"],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return int(result.stdout.strip().splitlines()[0])
    return None


def kill_spotify() -> None:
    subprocess.run(["pkill", "-x", "Spotify"], capture_output=True)
    for _ in range(10):
        if spotify_pid() is None:
            return
        time.sleep(0.5)


def launch_spotify() -> None:
    subprocess.Popen(["open", "-a", "Spotify"])


def check_for_update(spicetify_bin: str) -> bool:
    logging.info("Checking for spicetify update...")
    result = subprocess.run(
        [spicetify_bin, "update"],
        capture_output=True,
        text=True,
        env=SUBPROCESS_ENV,
    )
    if result.stdout.strip():
        logging.info(result.stdout.strip())
    if result.returncode != 0:
        logging.error("spicetify update failed: %s", result.stderr.strip())
        return False
    combined = (result.stdout + result.stderr).lower()
    if "up-to-date" in combined or "up to date" in combined:
        logging.info("spicetify is up to date — leaving Spotify running")
        return False
    return True


def apply_spicetify(spicetify_bin: str) -> bool:
    logging.info("Running spicetify apply...")
    result = subprocess.run(
        [spicetify_bin, "apply"],
        capture_output=True,
        text=True,
        env=SUBPROCESS_ENV,
    )
    if result.stdout.strip():
        logging.info(result.stdout.strip())
    if result.returncode != 0:
        logging.error("spicetify apply failed: %s", result.stderr.strip())
        return False
    return True


def watch() -> None:
    spicetify_bin = resolve_spicetify_bin()
    if spicetify_bin is None:
        logging.error(
            "Could not find the spicetify binary. Install spicetify, or set "
            "SPICETIFY_BIN at the top of main.py to its full path."
        )
        sys.exit(1)

    logging.info("Spicetify updater started (polling every %ds)", POLL_INTERVAL)
    logging.info("Using spicetify at %s", spicetify_bin)
    was_running = spotify_pid() is not None
    just_relaunched = False

    while True:
        is_running = spotify_pid() is not None

        if is_running and not was_running:
            if just_relaunched:
                logging.info("Spotify relaunched by updater — resuming watch")
                just_relaunched = False
            else:
                logging.info("Spotify opened — checking for spicetify update")
                time.sleep(2)
                has_update = check_for_update(spicetify_bin)
                if has_update:
                    kill_spotify()
                    time.sleep(1)
                    ok = apply_spicetify(spicetify_bin)
                    time.sleep(1)
                    launch_spotify()
                    if ok:
                        logging.info("Done — Spotify relaunched with spicetify applied")
                    else:
                        logging.warning("spicetify apply had errors; Spotify relaunched anyway")
                    just_relaunched = True

        was_running = is_running
        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    _configure_logging()
    try:
        watch()
    except KeyboardInterrupt:
        logging.info("Spicetify updater stopped")
