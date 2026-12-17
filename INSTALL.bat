@echo off
rem OneTake Shorts: double-click to install everything (Python 3.11, ffmpeg, Blender bpy, voice model, Claude skill) and self-test.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0onetake-shorts\install\setup.ps1" %*
