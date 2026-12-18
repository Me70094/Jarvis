
@echo off
title Jarvis Voice Startup

cd /d "%~dp0voice"


echo ==========================
echo       JARVIS START
echo ==========================

echo.
echo [1/4] Starte Recorder...
python3 recorder.py
if errorlevel 1 goto error

echo.
echo [2/4] Starte Bridge...
python3 bridge.py
if errorlevel 1 goto error

echo.
echo [3/4] Starte Delivery...
python3 delivery.py
if errorlevel 1 goto error

echo.
echo [4/4] Starte Output...
python3 output.py
if errorlevel 1 goto error

echo.
echo Jarvis-Durchlauf abgeschlossen.
exit /b 0

:error
echo.
echo FEHLER: Ein Programm wurde nicht erfolgreich beendet.
exit /b 1
