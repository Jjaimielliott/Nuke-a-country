@echo off
cd /d "%~dp0"
echo Rojo is syncing this folder to Roblox Studio. In Studio: Plugins tab, Rojo, Connect.
echo Leave this window open while you work. Close it to stop syncing.
rojo.exe serve
pause
