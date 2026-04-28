@echo off
chcp 65001 >nul
echo ============================================
echo   Сборка OCR App в .exe (PyInstaller)
echo ============================================
echo.

pip install pyinstaller >nul 2>&1

echo Сборка...
pyinstaller build_exe.spec --clean

echo.
if exist dist\OCR_App.exe (
    echo [OK] Готово! Файл: dist\OCR_App.exe
) else (
    echo [ОШИБКА] Сборка не удалась.
)
pause
