@echo off
setlocal
"%~dp0wasmtime.exe" run -C cache=n --allow-precompiled --dir . --argv0 pandoc "%~dp0pandoc.cwasm" %*
exit /b %ERRORLEVEL%
