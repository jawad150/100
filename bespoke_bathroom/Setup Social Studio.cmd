@echo off
rem Bespoke Bathroom UK - Social Studio setup for Windows.
rem Double-click to install or reinstall. It downloads the latest version from GitHub.
title Social Studio setup
powershell -NoProfile -ExecutionPolicy Bypass -Command "& ([scriptblock]::Create((Invoke-RestMethod -UseBasicParsing 'https://raw.githubusercontent.com/jawad150/social-studio/main/install.ps1')))"
echo.
pause
