@echo off
setlocal
set "TREE_PYTHON=%~dp0..\Christmas-Tree-venv\Scripts\python.exe"
if not exist "%TREE_PYTHON%" (
    echo The Christmas Tree Python environment is missing.
    echo Expected: "%TREE_PYTHON%"
    pause
    exit /b 1
)
pushd "%~dp0" || exit /b 1
"%TREE_PYTHON%" tree.py
set "TREE_EXIT=%ERRORLEVEL%"
popd
if not "%TREE_EXIT%"=="0" pause
exit /b %TREE_EXIT%
