"""Create links for batch portals."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import win32com.client
from rich.console import Console

console = Console()
print = console.print  # noqa: A001


project_path = Path(__file__).parent.parent
batch_parent = project_path / "portal" / "batches"
shortcut_parent = project_path / "portal" / "links"
default_working_directory = project_path / "tmp"
icon_path = project_path / "assets" / "icons"

print(f"{project_path=}")
print(f"{batch_parent=}")
print(f"{shortcut_parent=}")
print(f"{default_working_directory=}")
print(f"{icon_path=}")


@dataclass
class LnkPortalData:
    """Portal lnk shortcut data."""

    target_path: Path
    """Path to target batch file."""
    shortcut_parent: Path
    """Path to parent directory for shortcut."""
    name: str | None = None
    """Name of the shortcut (without .lnk).
    Defaults to the stem of target_path."""
    working_directory: Path | None = None
    """Working directory for the shortcut."""
    icon_path: Path | None = None
    """Path to icon file for the shortcut."""
    description: str | None = None
    """Description for the shortcut."""
    hotkey: str | None = None
    """Hotkey combination for the shortcut."""


portals: list[LnkPortalData] = [
    LnkPortalData(
        target_path=batch_parent / "resume.bat",
        working_directory=default_working_directory,
        shortcut_parent=shortcut_parent,
        icon_path=icon_path / "sunrise_weather_icon_151777.ico",
        hotkey="Ctrl+Shift+Alt+R",
    ),
    LnkPortalData(
        target_path=batch_parent / "sleep.bat",
        working_directory=default_working_directory,
        shortcut_parent=shortcut_parent,
        icon_path=icon_path / "moon_weather_full_icon_151779.ico",
    ),
]


class WindowStyle(Enum):
    """Defines Windows shortcut window display styles.

    Attributes:
    - NORMAL (1): Open the window with the default size.
    - MAXIMIZED (3): Open the window maximized.
    - MINIMIZED (7): Open the window minimized.
    """

    NORMAL = 1
    """Normal window."""
    MAXIMIZED = 3
    """Maximized window."""
    MINIMIZED = 7
    """Minimized window."""


def make_lnk(  # noqa: PLR0913
    shortcut_path: str | Path,
    target_path: str | Path,
    arguments: str | None = None,
    working_dir: str | Path | None = None,
    icon: str | Path | None = None,
    description: str | None = None,
    window_style: WindowStyle | None = None,
    hotkey: str | None = None,
) -> None:
    """Create a Windows shortcut (.lnk).

    Parameters:
    - shortcut_path (str | Path): Output path for the shortcut (.lnk).
    - target_path (str | Path): Target path for the shortcut.
        (usually .exe, .bat, etc.).
    - arguments (str | None): Arguments passed to the target program.
    - working_dir (str | Path | None): Starting directory,
        defaults to the folder containing `target_path`.
    - icon (str | Path | None): Icon path, format 'path,icon_index' or 'path'.
    - description (str | None): Shortcut description.
    - window_style (WindowStyle | None): Window display style
        (WindowStyle Enum).
    - hotkey (str | None): Hotkey combination, e.g., "Ctrl+Alt+S".
    """
    shortcut_path = Path(shortcut_path)
    target_path = Path(target_path)
    working_directory = Path(working_dir or target_path.parent)

    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(str(shortcut_path))
    shortcut.TargetPath = str(target_path)
    shortcut.WorkingDirectory = str(working_directory)

    if arguments:
        shortcut.Arguments = arguments
    if icon:
        shortcut.IconLocation = str(icon)
    if description:
        shortcut.Description = description
    if window_style:
        shortcut.WindowStyle = window_style.value
    if hotkey:
        shortcut.Hotkey = hotkey

    shortcut.save()


for i, portal in enumerate(portals):
    portal_name = portal.name or portal.target_path.stem
    print(f"Making shortcut {i + 1}/{len(portals)}: {[portal_name]}")
    cwd = portal.working_directory and portal.working_directory.absolute()
    make_lnk(
        shortcut_path=(shortcut_parent / (portal_name + ".lnk")).absolute(),
        target_path=portal.target_path.absolute(),
        working_dir=cwd,
        icon=portal.icon_path and portal.icon_path.absolute(),
        description=portal.description,
        hotkey=portal.hotkey,
    )
