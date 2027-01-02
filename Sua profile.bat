@echo off
chcp 65001 >nul
title Sua profile GitHub
cd /d "%~dp0"
where node >nul 2>nul || (echo Can cai Node.js truoc: https://nodejs.org & pause & exit /b 1)
if not exist node_modules\yaml call npm ci --no-audit --no-fund
node profile\editor.mjs
pause
