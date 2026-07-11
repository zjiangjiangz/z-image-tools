@echo off
REM Z-Image-Turbo image generation (ComfyUI GPU) for Claude Code
REM Usage: imgen.bat "prompt text" [output.png]
setlocal

set PYTHON=python
set SCRIPT=%~dp0generate.py
set PROMPT=%~1
set OUTPUT=%~2

if "%PROMPT%"=="" (
    echo Usage: imgen.bat "prompt" [output.png]
    exit /b 1
)

if "%OUTPUT%"=="" (
    "%PYTHON%" "%SCRIPT%" -p "%PROMPT%"
) else (
    "%PYTHON%" "%SCRIPT%" -p "%PROMPT%" -o "%OUTPUT%"
)
