# GR-DASX (Windows helpers)

PowerShell helpers for running the existing **GR-DAS Unified Suite** on Windows.
The scripts in this folder wrap the main project so you get a Windows-friendly
setup and launch flow without needing GNU make.

> All commands below assume you are running inside **PowerShell 7+** with
> execution policy set to allow local scripts (`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).

## 1. Create / update the virtual environment

```powershell
cd path\to\GR-DAS_Unified\GR_DASX
.\setup.ps1
```

- By default the script uses `py -3.10` to create the virtual environment under `GR_DASX\venv`.
- Override the interpreter if needed: `.\setup.ps1 -PythonCommand "C:\Python310\python.exe"`.
- Skip editable install (rare) with `-NoEditable`.

## 2. Run the CLI (any command)

```powershell
.\gr-das.ps1 --help
.\gr-das.ps1 up --trainer --dashboard what-if
```

The script activates the virtual environment for you and executes
`python -m gr_das.cli.app ...`, so every subcommand from the Unix workflow is available.

## 3. Start the full stack quickly

```powershell
.\start-stack.ps1           # mega dashboard + API + receiver + simulator
.\start-stack.ps1 -Trainer  # include the online trainer
.\start-stack.ps1 -NoApi    # disable the FastAPI strategy service
```

Internally this delegates to `gr-das up` with the appropriate flags.

## 4. Team Stein utilities

```powershell
.\team-stein.ps1 -Replay -Speed 8.0
.\team-stein.ps1 -ExportDir "C:\demos\stein"
```

- `-Replay` streams `Team_Stein_Pack\team_stein_demo_telemetry.csv` to the UDP receiver (default `127.0.0.1:5005`).
- `-ExportDir` copies the Team Stein asset bundle (CSV, PNGs, branding JSON, README) into a destination folder.
- All flags mirror the cross-platform Typer command (`gr-das team-stein`).

## 5. Manual commands (if you prefer)

Everything still lives at the project root, so you can always drop into the
virtualenv directly:

```powershell
.\venv\Scripts\Activate.ps1
gr-das --help
python -m gr_das.cli.app up
```

The helper scripts simply automate those steps and keep the Windows environment
isolated from the rest of the repository.
