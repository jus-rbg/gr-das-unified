# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['scripts/cli.py'],
    pathex=['src'],
    binaries=[],
    datas=[('Team_Stein_Pack', 'Team_Stein_Pack'), ('assets', 'assets'), ('scripts', 'scripts'), ('src', 'src'), ('data', 'data'), ('artifacts', 'artifacts'), ('branding.json', 'branding.json'), ('theme.css', 'theme.css'), ('exports', 'exports')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='gr-das-demo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
