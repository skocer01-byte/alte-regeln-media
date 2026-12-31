@echo off
rem Doppelklick rendert alle Folgen, die noch fehlen. Beim ersten Mal wird
rem Blender als Python-Modul geladen (rund 360 MB), danach geht es sofort los.
rem Mit Angabe geht auch eine bestimmte Folge: "Folge rendern.bat" e01
setlocal
cd /d "%~dp0"
if not exist uv.exe (
  echo Lade uv ...
  curl -L -s -o uv.zip https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip || goto fehler
  tar -xf uv.zip uv.exe || goto fehler
  del uv.zip
)
set PYTHONUTF8=1
rem Python und Blender bleiben in diesem Ordner, nichts landet im Benutzerprofil
set UV_PYTHON_INSTALL_DIR=%~dp0programme\python
set UV_CACHE_DIR=%~dp0programme\cache
"%~dp0uv.exe" run --no-project --python 3.13 --with bpy==5.3.1 --with imageio-ffmpeg python start.py %*
if errorlevel 1 goto fehler
if "%OHNE_PAUSE%"=="" pause
exit /b 0
:fehler
echo.
echo Da ging etwas schief. Den Text oben einfach an Claude schicken.
if "%OHNE_PAUSE%"=="" pause
exit /b 1
