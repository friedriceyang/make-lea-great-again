@echo off
chcp 65001 >nul
rem 双击启动中台看板，固定地址 http://127.0.0.1:8899/
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0启动中台看板.ps1"
