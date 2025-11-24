# GR-DAS Unified Suite

Everything from the Starter Kit, Pro Add-On, and Ultimate Suite is now in a single project.

## What You Get

- **Live telemetry ingest** (UDP receiver + simulator) with CSV/Parquet persistence.
- **Dashboards**: starter Streamlit view, Pro What-If tool, and the mega dashboard that mixes live charts, sector analytics, and export tooling.
- **AI utilities**: online learning trainer, Monte Carlo scenario simulator, anomaly detector, and multi-stint strategy search.
- **Ultimate extras**: feature store snapshots, replay broadcaster, voice coach cues, rule-based alerts, and FastAPI strategy service.
- **Operator tooling**: Rich Typer CLI, live telemetry summary snapshot, rolling speed envelope, and export automation.

## Quickstart

```bash
cd GR-DAS_Unified
python -m venv .pyi-env
source .pyi-env/bin/activate
 # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Windows helpers
- Prefer a scripted setup? See `GR_DASX/` for PowerShell tooling:
  - `GR_DASX\setup.ps1` — create / update `GR_DASX\venv` with all dependencies.
  - `GR_DASX\gr-das.ps1` — run any CLI command without activating the venv yourself.
  - `GR_DASX\start-stack.ps1` / `team-stein.ps1` — wrappers for the stack launcher and Team Stein automation.

## Make Targets
- `make install` — create `venv/`, upgrade pip, install dependencies, and verify the Typer CLI entrypoint (automatically sources the venv).
- `make cli` — print the installed `gr-das` CLI help with the venv activated.
- `make ccli` — run the repository version of the CLI (`python scripts/cli.py --help`) using the activated venv.
- `make mega-dashboard` — launch the Streamlit mega dashboard through the CLI.
- `make release-zip` — build a GitHub-ready `gr-das-unified-source.zip` (skips venvs, build/dist outputs, and large telemetry captures).
- `make clean` — remove the local virtual environment.
- `./gr-das --help` — use the auto-generated wrapper to call the CLI without manually activating the venv.
- Direnv users: run `direnv allow` once to load `.envrc`, which adds `venv/bin` and the project root to `PATH` and registers a `gr-das` alias for bare usage.

## GitHub / Sharing

- The new `.gitignore` keeps virtualenvs, build artifacts, exports, and the >100MB `data/telemetry_live.csv` out of commits.
- Create a repo you can push right away:
  ```bash
  git init
  git add .
  git commit -m "Initial import"
  ```
- Build a clean zip for hand-off (source + assets + demo telemetry, no heavy artifacts):
  ```bash
  make release-zip
  ```
- Need to distribute the large `data/telemetry_live.csv` capture? Ship it separately or via Git LFS so GitHub size limits stay happy.

## PyInstaller One-File Binary
- Build the bundled CLI (includes Team Stein assets, data, artifacts, scripts, branding, theme):
  ```bash
  source .pyi-env/bin/activate  # optional, clean build env with deps + PyInstaller
  pyinstaller gr-das-demo.spec
  ```
- Run from anywhere:
  ```bash
  ./dist/gr-das-demo --help
  ./dist/gr-das-demo team-stein --replay --speed 50 --export-dir /tmp/team-stein-demo
  ./dist/gr-das-demo snapshot
  ```
- Dashboard commands (`mega-dashboard`, `dashboards`, `up`) need `streamlit` available on PATH on the host. If it’s missing you’ll get a clear “streamlit not found” error instead of a crash.

## Running Things

- Install the package in editable mode (optional): `pip install -e .`
- Full stack via the new Typer CLI:
  - `python scripts/cli.py up` *(alias for `gr-das up` when installed; starts receiver, simulator, mega dashboard, trainer, and API)*
  - Toggle extras: `python scripts/cli.py up --no-trainer --no-api`
- Quick utilities:
  - `python -m gr_das.cli.app snapshot` — stats for the last 2 minutes
  - `python -m gr_das.cli.app export` — create an export bundle
  - `python -m gr_das.cli.app dashboards --variant what-if`
  - `python -m gr_das.cli.app team-stein --replay` — stream the Team Stein telemetry to the default UDP receiver
  - `gr-das mega-dashboard` — open the Streamlit mega dashboard directly
  - `gr-das --version` — confirm the installed package version
  - `./gr-das <command>` — run the CLI through the wrapper when the venv is not activated
  - With direnv enabled (`direnv allow`), `gr-das <command>` is available directly after you `cd` into the repo (alias + PATH injection)

Individual scripts are still available:
- `python scripts/run_simulator.py`
- `python scripts/run_receiver.py`
- `streamlit run scripts/run_dashboard.py`
- `streamlit run scripts/run_what_if.py`
- `streamlit run scripts/mega_dashboard.py`
- `python scripts/run_online_trainer.py`
- `python scripts/run_api.py`

All scripts auto-bootstrap `src/` onto `PYTHONPATH`, so you can run them from the project root without extra env vars.

## Paths & Artifacts

- Telemetry files live in `data/`.
- Online trainer writes to `artifacts/`.
- Session exports go to `exports/`.
- Update the root `branding.json` and `theme.css` to reskin the Streamlit mega dashboard; a mirrored copy of the Team Stein assets lives under `assets/team_stein/`.

The shared paths are centralised in `gr_das.config` if you want to tweak them.

## Team Stein Demo Pack
Sample assets live under `Team_Stein_Pack/`:
- Telemetry replay: `Team_Stein_Pack/team_stein_demo_telemetry.csv`
- Branding data: `Team_Stein_Pack/branding.json`
- Reference visuals: `Team_Stein_Pack/plot_speed_over_time.png` and `Team_Stein_Pack/plot_track_map.png`
- Companion notes: `Team_Stein_Pack/README_TEAM_STEIN.md`
- The same files are synced to `assets/team_stein/` so exports can bundle branding collateral automatically.
- Session exports now include `branding.json`, a generated `summary.pdf`, and a `branding_assets/` folder with the reference visuals.

Replay the telemetry with:

```bash
python -m gr_das.replay.player Team_Stein_Pack/team_stein_demo_telemetry.csv
```

Use the included imagery and branding metadata when presenting the suite for Team Stein stakeholders.

Prefer the CLI? Try:

```bash
python -m gr_das.cli.app team-stein --replay --export-dir exports/team-stein-demo
```

That command streams the telemetry and copies the assets into the target directory for quick sharing.

## Flutter Command Center hand-off
- The Flutter app expects a running API at `http://127.0.0.1:8080` by default. Two ways to supply it:
  1. Use the PyInstaller binary: `./dist/gr-das-demo up --dashboard starter` (starts receiver + simulator + trainer + API).
  2. From source: `python scripts/cli.py up --dashboard starter`.
- In `gazoo_flutter_app`, `make full-run` (or `./scripts/run_full_stack.sh`) will:
  - Start the stack using the PyInstaller binary if present (falls back to the dev CLI).
  - Launch `flutter run` with `GR_DAS_API_URL` injected.
  - Trap exit to stop the backend when Flutter closes.

## Next Steps

- Feed your own telemetry into `gr_das.ingest.receiver`.
- Extend rules in `gr_das.alerts` or swap the anomaly detector in `gr_das.ai.strategy`.
- Containerise or deploy the FastAPI app at `gr_das.api`.
- Explore the Typer CLI source in `gr_das/cli/app.py` to tailor commands for your workflow.
# gr-das-unified
# gr-das-unified
# gr-das-unified
