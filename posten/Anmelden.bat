@echo off
rem Doppelklick meldet YouTube und Instagram einmalig an. Beim ersten Mal
rem werden uv und Python geladen, danach geht es sofort los.
setlocal
cd /d "%~dp0"
if not exist uv.exe (
  echo Lade uv ...
  curl -f -L -s -S -o uv.zip https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip || goto fehler
  tar -xf uv.zip uv.exe || goto fehler
  del uv.zip
)
set PYTHONUTF8=1
uv.exe run --no-project --python 3.13 python anmelden.py
if errorlevel 1 goto fehler
if "%OHNE_PAUSE%"=="" pause
exit /b 0
:fehler
echo.
echo Die Anmeldung ist nicht fertig geworden. Starte sie einfach noch einmal.
echo Wenn es wieder nicht klappt, beschreibe Claude die Meldung oben.
echo Schicke dabei niemals Zugangsdaten mit.
if "%OHNE_PAUSE%"=="" pause
exit /b 1
