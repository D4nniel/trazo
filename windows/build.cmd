@echo off
setlocal
cd /d "%~dp0"
set "framework=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319"
if not exist "%framework%\csc.exe" set "framework=%WINDIR%\Microsoft.NET\Framework\v4.0.30319"
if not exist "..\output" mkdir "..\output"
"%framework%\csc.exe" /nologo /utf8output /codepage:65001 /target:winexe /out:..\output\Controles.exe /reference:"%framework%\WPF\UIAutomationClient.dll" /reference:"%framework%\WPF\UIAutomationTypes.dll" /reference:"%framework%\WPF\WindowsBase.dll" Controles.cs
exit /b %errorlevel%
