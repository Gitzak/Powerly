# Powerly

Powerly alerts you when your Windows laptop's battery drops to or below a level you choose. The notification stays on screen and the sound repeats until you plug in your charger.

Powerly works offline and runs in the system tray. Open it to check your battery level, charging status and estimated time remaining when Windows provides it.

<p align="center">
  <img src="docs/powerly.png" width="414" alt="Powerly in the Lime theme with a 25% alert threshold, a 20-second repeat interval and a test notification">
</p>

## Get started

### Run from source

You'll need **64-bit Windows and 64-bit Python 3.14**. Download and extract the project, then open PowerShell in the folder containing `main.py`. If Powerly is already running, right-click its tray icon and select **Quit** first.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The first two commands set up the environment. After that, you only need the last command to launch Powerly.

### Use the Windows installer

If you have `Powerly-Setup.exe`, run it and follow the prompts. The installer sets up Powerly for your Windows account and enables **Start with Windows** by default. You can turn it off in **Settings**.

The repository contains the source code. To create your own installer, see [Build the installer](#build-the-installer).

## Set up an alert

1. Open **Settings** in the compact window.
2. Set the **Alert threshold** and choose an **Alert sound**. Click **Listen** to hear it once.
3. Set **Repeat every** to the number of seconds between sounds. Use **Position** to choose where the notification appears.
4. Click **Test notification** to see and hear a preview, even while charging.

The screenshot shows a test alert while the laptop is charging at 89%. With those settings, a real alert starts when the laptop is running on battery at **25% or below**. The sound repeats every **20 seconds** until you plug in the charger.

| Setting | Options | Default |
| --- | --- | --- |
| Alert threshold | 1% to 100% | 25% |
| Alert sound | 5 sounds | Soft descent |
| Repeat every | 1 to 3,600 seconds | 3 seconds |
| Position | Any corner of the primary display | Bottom right |
| Theme | 10 colors | Mint |

Powerly saves your settings automatically in `%LOCALAPPDATA%\Powerly\settings.ini`. Click **Settings ×** to return to the compact view.

## Run in the background

Closing the window keeps battery monitoring active. Click the lightning bolt near the Windows clock to reopen Powerly. If the icon is hidden, click the **^** arrow. To stop monitoring, right-click the icon and select **Quit**.

Powerly checks the battery once per second while your PC is awake. If you can't hear an alert, check the Windows volume and click **Listen**. A one-second interval can cut off the end of longer sounds.

## Language

Powerly and its installer follow your Windows display language. They support English and French and use English for other languages. After changing your display language, quit Powerly from the system tray and reopen it. Your settings stay the same.

## Development

Powerly uses PySide6 for the interface and the Windows `GetSystemPowerStatus` function to read battery information.

### Run the tests

After setting up the Python environment, run the test suite from the project folder.

```powershell
.\.venv\Scripts\python.exe test_power.py
```

The tests simulate battery readings and audio playback. They also check the WAV files, language selection, themes and compact and expanded views.

### Build the installer

Install Inno Setup 6 and add the folder containing `ISCC.exe` to your `PATH`. Then run the build script in PowerShell.

```powershell
.\build.ps1
```

PyInstaller creates the app in `dist\Powerly\`. Inno Setup packages it as `dist\Powerly-Setup.exe`.

## Credits

- **Now** typeface by Alfredo Marco Pradil, licensed under the [SIL Open Font License](assets/OFL.txt).
- Alert sounds adapted from [Kenney's Digital SFX Set](https://opengameart.org/node/12493) under CC0. See the [source files and modifications](assets/SOUNDS.txt).
