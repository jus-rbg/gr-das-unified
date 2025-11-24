"""Rich Typer CLI for orchestrating the GR-DAS suite."""

from __future__ import annotations

import importlib.metadata
import os
import shutil
import signal
import subprocess
import sys
import time
import multiprocessing
from pathlib import Path
from typing import Iterable

import typer
from rich.console import Console
from rich.table import Table

from ..config import CSV_PATH, ARTIFACTS_DIR
from ..exporter import export_session
from ..ingest.receiver import run_receiver
from ..ingest.simulator import run_simulator
from ..ai.online import run_online_trainer
from ..process import load_recent, summarise_window
from ..api import app as api_app
import uvicorn

console = Console()
app = typer.Typer(help='Control the GR-DAS Unified Suite.')

def _project_root() -> Path:
    if hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[3]


PROJECT_ROOT = _project_root()
SCRIPTS_DIR = PROJECT_ROOT / 'scripts'
TEAM_STEIN_DIR = PROJECT_ROOT / 'Team_Stein_Pack'
IS_FROZEN = bool(getattr(sys, 'frozen', False)) or hasattr(sys, '_MEIPASS')


RECEIVER_CMD = [sys.executable, str(SCRIPTS_DIR / 'run_receiver.py')]
SIMULATOR_CMD = [sys.executable, str(SCRIPTS_DIR / 'run_simulator.py')]
TRAINER_CMD = [sys.executable, str(SCRIPTS_DIR / 'run_online_trainer.py')]
API_CMD = [sys.executable, str(SCRIPTS_DIR / 'run_api.py')]
MEGA_DASH_CMD = [sys.executable, '-m', 'streamlit', 'run', str(SCRIPTS_DIR / 'mega_dashboard.py')]
STARTER_DASH_CMD = [sys.executable, '-m', 'streamlit', 'run', str(SCRIPTS_DIR / 'run_dashboard.py')]
WHAT_IF_CMD = [sys.executable, '-m', 'streamlit', 'run', str(SCRIPTS_DIR / 'run_what_if.py')]


def _show_version() -> None:
    try:
        version_str = importlib.metadata.version('gr-das')
    except importlib.metadata.PackageNotFoundError:
        version_str = 'unknown'
    console.print(f'gr-das {version_str}')
    raise typer.Exit()


def _start(cmd: list[str], name: str) -> subprocess.Popen:
    executable = cmd[0]
    executable_path = Path(executable)
    is_executable_file = executable_path.is_file() and os.access(executable_path, os.X_OK)
    if not (is_executable_file or shutil.which(executable)):
        raise typer.BadParameter(f'Command "{executable}" not found on PATH')
    env = os.environ.copy()
    src_path = str(PROJECT_ROOT / 'src')
    existing_py_path = env.get('PYTHONPATH', '')
    env['PYTHONPATH'] = f"{src_path}{os.pathsep}{existing_py_path}" if existing_py_path else src_path
    if Path(executable).name == 'streamlit':
        firefox = shutil.which('firefox')
        if firefox:
            env.setdefault('BROWSER', firefox)
        else:
            env.setdefault('BROWSER', 'firefox')
    console.log(f"starting [bold]{name}[/] → {' '.join(cmd)}")
    return subprocess.Popen(cmd, cwd=PROJECT_ROOT, env=env)


def _terminate(processes: Iterable[object]) -> None:
    for proc in processes:
        try:
            if isinstance(proc, subprocess.Popen):
                if proc.poll() is None:
                    proc.send_signal(signal.SIGINT)
            elif isinstance(proc, multiprocessing.Process):
                if proc.is_alive():
                    proc.terminate()
        except Exception:
            continue
    for proc in processes:
        try:
            if isinstance(proc, subprocess.Popen):
                if proc.poll() is None:
                    proc.wait(timeout=5)
            elif isinstance(proc, multiprocessing.Process):
                if proc.is_alive():
                    proc.join(timeout=5)
        except Exception:
            continue


def _spawn_process(target, name: str, args: tuple = ()) -> multiprocessing.Process:
    proc = multiprocessing.Process(target=target, name=name, args=args)
    proc.start()
    console.log(f"starting [bold]{name}[/] (pid {proc.pid})")
    return proc


def _run_api() -> None:
    uvicorn.run(api_app, host='127.0.0.1', port=8080)


def _run_receiver_proc() -> None:
    asyncio.run(run_receiver())


def _run_simulator_proc() -> None:
    run_simulator()


def _run_trainer_proc() -> None:
    Path(ARTIFACTS_DIR).mkdir(parents=True, exist_ok=True)
    run_online_trainer(CSV_PATH, ARTIFACTS_DIR, 2)


def _is_alive(proc: object) -> bool:
    if isinstance(proc, subprocess.Popen):
        return proc.poll() is None
    if isinstance(proc, multiprocessing.Process):
        return proc.is_alive()
    return False


def _exit_code(proc: object) -> int | None:
    if isinstance(proc, subprocess.Popen):
        return proc.returncode
    if isinstance(proc, multiprocessing.Process):
        return proc.exitcode
    return None


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        '--version',
        help='Show the GR-DAS package version and exit.',
        is_eager=True,
    ),
) -> None:
    """Shared CLI options."""
    if version:
        _show_version()


@app.command()
def up(
    include_trainer: bool = typer.Option(
        True,
        '--trainer/--no-trainer',
        help='Run the online trainer loop.',
        show_default=True,
    ),
    include_api: bool = typer.Option(True, '--api/--no-api', help='Run the FastAPI strategy service.'),
    dashboard: str = typer.Option('mega', help='Dashboard to launch (mega|starter|what-if).'),
) -> None:
    """Spin up the full telemetry stack."""
    processes: list[object] = []
    try:
        if IS_FROZEN:
            processes.append(_spawn_process(_run_receiver_proc, 'receiver'))
            processes.append(_spawn_process(_run_simulator_proc, 'simulator'))
        else:
            processes.append(_start(RECEIVER_CMD, 'receiver'))
            processes.append(_start(SIMULATOR_CMD, 'simulator'))
        match dashboard:
            case 'mega':
                processes.append(_start(MEGA_DASH_CMD, 'mega dashboard'))
            case 'starter':
                processes.append(_start(STARTER_DASH_CMD, 'starter dashboard'))
            case 'what-if':
                processes.append(_start(WHAT_IF_CMD, 'what-if dashboard'))
            case _:
                console.print(f"[yellow]Unknown dashboard {dashboard}; skipping UI launch.[/]")
        if include_trainer:
            if IS_FROZEN:
                processes.append(_spawn_process(_run_trainer_proc, 'online trainer'))
            else:
                processes.append(_start(TRAINER_CMD, 'online trainer'))
        if include_api:
            if IS_FROZEN:
                processes.append(_spawn_process(_run_api, 'strategy API'))
            else:
                processes.append(_start(API_CMD, 'strategy API'))

        console.print('[green]Stack running. Press Ctrl+C to stop.[/]')
        while any(_is_alive(proc) for proc in processes):
            for proc in processes:
                if not _is_alive(proc):
                    code = _exit_code(proc)
                    try:
                        cmd = getattr(proc, 'args', None) or getattr(proc, 'name', None)
                    except Exception:
                        cmd = None
                    console.print(f'[red]{cmd} exited with {code}[/]')
                    raise typer.Exit(code or 1)
            time.sleep(1)
    except KeyboardInterrupt:
        console.print('\n[cyan]Stopping stack...[/]')
    finally:
        _terminate(processes)
        console.print('[green]All processes stopped.[/]')


@app.command()
def snapshot(seconds: int = typer.Option(120, help='Telemetry window in seconds.')) -> None:
    """Print a quick summary of recent telemetry."""
    df = load_recent(str(CSV_PATH), seconds=seconds)
    summary = summarise_window(df)
    table = Table(title=f'GR-DAS Snapshot (last {seconds}s)')
    for key, value in summary.as_dict().items():
        formatted = f'{value:.2f}' if isinstance(value, float) else str(value)
        table.add_row(key.replace('_', ' ').title(), formatted)
    console.print(table)


@app.command()
def export() -> None:
    """Bundle the current session to the exports directory."""
    bundle = export_session()
    console.print(f'[green]Exported session to {bundle}[/]')


@app.command()
def receiver() -> None:
    """Run only the UDP receiver."""
    if IS_FROZEN:
        _run_receiver_proc()
    else:
        subprocess.run(RECEIVER_CMD, cwd=PROJECT_ROOT, check=False)


@app.command()
def simulator() -> None:
    """Run only the UDP simulator."""
    if IS_FROZEN:
        _run_simulator_proc()
    else:
        subprocess.run(SIMULATOR_CMD, cwd=PROJECT_ROOT, check=False)


@app.command()
def trainer() -> None:
    """Run only the online trainer loop."""
    if IS_FROZEN:
        _run_trainer_proc()
    else:
        subprocess.run(TRAINER_CMD, cwd=PROJECT_ROOT, check=False)


@app.command()
def api() -> None:
    """Run only the FastAPI service."""
    if IS_FROZEN:
        _run_api()
    else:
        subprocess.run(API_CMD, cwd=PROJECT_ROOT, check=False)


@app.command()
def dashboards(
    variant: str = typer.Option('mega', help='Dashboard to launch (mega|starter|what-if).'),
) -> None:
    """Launch a specific dashboard."""
    mapping = {'mega': MEGA_DASH_CMD, 'starter': STARTER_DASH_CMD, 'what-if': WHAT_IF_CMD}
    cmd = mapping.get(variant)
    if not cmd:
        raise typer.BadParameter(f'Unknown dashboard "{variant}"')
    proc = _start(cmd, f'{variant} dashboard')
    proc.wait()


@app.command('mega-dashboard')
def mega_dashboard() -> None:
    """Launch the Streamlit mega dashboard."""
    proc = _start(MEGA_DASH_CMD, 'mega dashboard')
    proc.wait()


@app.command()
def team_stein(
    replay: bool = typer.Option(False, '--replay', help='Stream the Team Stein telemetry over UDP.'),
    host: str = typer.Option('127.0.0.1', '--host', show_default=True, help='UDP host for the replay stream.'),
    port: int = typer.Option(5005, '--port', show_default=True, help='UDP port for the replay stream.'),
    speed: float = typer.Option(10.0, '--speed', min=0.1, show_default=True, help='Wall-clock speed multiplier for the replay.'),
    export_dir: Path = typer.Option(None, '--export-dir', file_okay=False, dir_okay=True, exists=False, resolve_path=True, help='Copy Team Stein assets into this directory.'),
) -> None:
    """Work with the bundled Team Stein demo assets."""
    assets = {
        'telemetry': TEAM_STEIN_DIR / 'team_stein_demo_telemetry.csv',
        'branding': TEAM_STEIN_DIR / 'branding.json',
        'speed_plot': TEAM_STEIN_DIR / 'plot_speed_over_time.png',
        'track_plot': TEAM_STEIN_DIR / 'plot_track_map.png',
        'readme': TEAM_STEIN_DIR / 'README_TEAM_STEIN.md',
    }
    missing = [name for name, path in assets.items() if not path.exists()]
    if missing:
        missing_list = ', '.join(missing)
        raise typer.BadParameter(f'Missing Team Stein assets: {missing_list}.')

    console.print('[bold]Team Stein Demo Pack[/]')
    for label, path in assets.items():
        console.print(f'- {label.replace("_", " ").title()}: {path}')

    if export_dir:
        export_dir.mkdir(parents=True, exist_ok=True)
        for path in assets.values():
            shutil.copy(path, export_dir / path.name)
        console.print(f'[green]Copied assets to {export_dir}[/]')

    if replay:
        console.print(f'[cyan]Replaying telemetry -> udp://{host}:{port} at {speed}x speed[/]')
        try:
            from gr_das.replay.player import replay_csv_to_udp

            replay_csv_to_udp(str(assets['telemetry']), host=host, port=port, speed=speed)
            console.print('[green]Replay finished.[/]')
        except KeyboardInterrupt:
            console.print('[yellow]Replay interrupted by user.[/]')
