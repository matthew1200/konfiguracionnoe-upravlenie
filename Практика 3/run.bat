@echo off
setlocal
pushd "%~dp0"
py -3 -m src %*
set "result=%errorlevel%"
popd
exit /b %result%
