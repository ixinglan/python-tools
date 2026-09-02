# PyInstaller 打包配置：uv run pyinstaller game2048.spec
# 产物在 dist/ 目录，macOS 为 game-2048，Windows 为 game-2048.exe

from PyInstaller.utils.hooks import collect_data_files

datas = []

a = Analysis(
    ["game2048/main.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="game-2048",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 窗口程序，不带黑色终端
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    name="game-2048",
)
