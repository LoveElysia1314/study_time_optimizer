from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "study_time_optimizer_gui"
VERSION = "v0.4.0"
ENTRY_SCRIPT = "study_time_optimizer_gui.py"
CONFIG_FILES = [
    "study_config.json",
    "study_presets.json",
    "study_panel_state.json",
]


def remove_if_exists(path: Path) -> None:
    if path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def main() -> None:
    print(f"Building {APP_NAME} {VERSION}")
    print()

    root = Path(__file__).resolve().parent
    entry_path = root / ENTRY_SCRIPT

    if not entry_path.exists():
        raise FileNotFoundError(f"Entry script not found: {entry_path}")

    # Clean old build artifacts to avoid stale files.
    remove_if_exists(root / "build")
    remove_if_exists(root / "dist")
    remove_if_exists(root / f"{APP_NAME}.spec")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onedir",
        "--name",
        APP_NAME,
        str(entry_path),
    ]

    subprocess.run(cmd, cwd=root, check=True)

    # Hard guarantee: remove config files from output if anything generated them.
    dist_app_dir = root / "dist" / APP_NAME
    for filename in CONFIG_FILES:
        remove_if_exists(dist_app_dir / filename)

    # Create a versioned compressed archive in the root directory.
    archive_name = f"{APP_NAME}-{VERSION}"
    archive_path = root / archive_name

    # Remove existing archive if it exists.
    remove_if_exists(archive_path.with_suffix(".zip"))

    # Create zip archive.
    shutil.make_archive(
        str(archive_path),
        "zip",
        root / "dist",
        APP_NAME,
    )

    archive_file = archive_path.with_suffix(".zip")
    print("Build completed.")
    print(f"Application: {dist_app_dir}")
    print(f"Archive: {archive_file}")
    print("No config files are bundled into the package.")


if __name__ == "__main__":
    main()
