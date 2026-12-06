@echo off
REM Genera dist\RetailPulse.exe (ejecutar en Windows, dentro de la carpeta del proyecto)
setlocal
cd /d "%~dp0"

if not exist .venv (
    echo [1/3] Creando entorno virtual...
    python -m venv .venv || goto :error
)
call .venv\Scripts\activate.bat

echo [2/3] Instalando dependencias...
python -m pip install --upgrade pip >nul
pip install -r requirements-dev.txt || goto :error

echo [3/3] Compilando .exe ...
pyinstaller --noconfirm --clean --onefile --name RetailPulse ^
    --add-data "app\static;app\static" ^
    --collect-submodules uvicorn ^
    --collect-submodules sqlalchemy.dialects.sqlite ^
    run.py || goto :error

echo.
echo ===== Listo: dist\RetailPulse.exe =====
pause
exit /b 0

:error
echo.
echo Algo fallo. Revisa el mensaje de arriba.
pause
exit /b 1
