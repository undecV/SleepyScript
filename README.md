# SleepyScript

[English](./README.md) | [正體中文](./README.zh-TW.md)

I have a small quirk: I don’t like turning off my computer when I go to sleep.  
Two large, pitch-black screens sitting in a dark room feel oddly oppressive.

SleepyScript is a set of “sleep mode” automation scripts for Windows.  
Its goal is to put the computer into a state of 🌙 low brightness, 🔇 low noise, and 🧘 low-distraction screen content **without shutting the system down**, making it suitable as a bedside display or for overnight standby use.

> :warning: Note: This project is provided as an “application example / proof of concept / exploration log.”  
> Due to its heavy dependence on specific hardware, third-party tools, installation paths, and personal configuration, **it is expected that this will not run out of the box on your system**.

## TL;DR

Windows lacks a complete system-level control interface for things like multi-monitor brightness control or scriptable native fan / performance modes.  
As a result, most practical solutions require **third-party tools + workarounds**, which are themselves highly dependent on hardware vendors and implementation details.

The scripts in this repository demonstrate how to integrate multiple third-party tools, glue them together with PowerShell and AutoHotkey, and ultimately automate the behavior of PC hardware and software.

If you are interested in the overall design rationale, please refer to [my blog post (Traditional Chinese)][windows-bedside-display].

[windows-bedside-display]: https://undecv.github.io/blog/posts/windows-bedside-display/

## Usage

> :warning: Note: Before executing any commands or scripts, please read through them carefully and modify the contents to fit your own environment.

### 1. Install Dependencies

- **Twinkle Tray** — a utility for controlling multi-monitor brightness.
- **G-Helper** — a third-party tool for controlling performance and fan settings on ASUS laptops.
- **AutoHotkey** — used to trigger applications that do not provide a CLI interface (e.g., G-Helper hotkeys).
- An infrequently used browser such as **Chrome Beta / Dev**, used only for displaying bedside screen content.
- *(Optional)* Python and related packages, required only if you want to run the shortcut generation helper.

All software can be installed via `winget`:

```powershell
winget install -e --id xanderfrangos.twinkletray
winget install -e --id seerge.g-helper
winget install -e --id Lexikos.AutoHotkey
winget install -e --id Google.Chrome.Dev
winget install -e --id Google.Chrome.Beta
```

### 2. Modify the Scripts

The script for entering “sleep mode” is
[`./portal/batches/sleep.ps1`](./portal/batches/sleep.ps1):

- Lower the brightness of all monitors via Twinkle Tray (set to `0`).
- Trigger G-Helper hotkeys to reduce fan speed (set to `Silent` mode).
- Launch the specified browser on designated monitors and record their PIDs to a temporary file (used later by the resume script).

The script for exiting “sleep mode” is
[`./portal/batches/resume.ps1`](./portal/batches/resume.ps1):

- Restore the brightness of all monitors via Twinkle Tray (set to `100`).
- Trigger G-Helper hotkeys via AutoHotkey to raise fan speed (set to `Balanced` mode).
- Close the specified browser processes based on the recorded PIDs in the temporary file.

The corresponding `*.bat` files exist solely to bypass PowerShell execution policy restrictions when launching the `*.ps1` scripts.

#### Known Difficulties and Limitations

1. Twinkle Tray does not support all monitors, especially very old displays using VGA interfaces (?).
    - If you actually run into this issue, you probably really should replace the monitor.
2. Due to security and vendor restrictions, fan and performance control is highly manufacturer-dependent, and most official tools cannot be automated via scripts.
    - G-Helper is a third-party replacement and only applies to ASUS machines.
    - For other vendors, you will need to find alternatives yourself, which is usually quite difficult.
3. G-Helper relies on keys such as `F17`, which cannot be triggered using the system-native `SendKeys()` API and therefore require AutoHotkey.
    - In `resume.ps1`, a temporary AHK script is generated in the temp directory, executed, and then deleted.
4. Chrome windows can be placed on specific monitors by explicitly setting window position:
    - Coordinates are specified in pixels, with the top-left corner of the primary monitor as the origin `(0, 0)`.
    - For example, with two FHD (1920×1080) monitors where the secondary monitor is on the left and the primary on the right, the secondary monitor’s origin is `(-1920, 0)` and the primary monitor’s origin is `(0, 0)`.

### 3. Run the Shortcut Generation Helper

[`./scripts/portal.py`](./scripts/portal.py) is a Python script that generates the corresponding Windows shortcuts.
After setting up a Python environment, adjust the configuration according to the instructions inside the script.

Trigger flow: **Shortcut → BAT script → PS1 script**

### 4. Execute the Scripts

Due to the way Windows is designed, shortcut hotkeys have limited scope and often fail in unintuitive ways.  
Specifically, if a shortcut with a hotkey is placed on the desktop, the hotkey only works when the desktop has focus.

In the example configuration, the most convenient way to trigger the shortcut is: press `Win + D` to switch to the desktop, then press `Ctrl + Shift + Alt + R` to trigger the shortcut.
