@echo off
chcp 65001 >nul
echo ============================================
echo   Установка OCR Распознавание для Windows
echo ============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден!
    echo Скачайте Python 3.10+ с https://python.org/downloads/
    echo Убедитесь, что отметили "Add Python to PATH" при установке.
    pause
    exit /b 1
)

echo [1/4] Установка зависимостей Python...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ОШИБКА] Не удалось установить зависимости Python.
    pause
    exit /b 1
)

echo.
echo [2/4] Проверка Tesseract OCR...
tesseract --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo [!] Tesseract OCR не найден!
    echo     Скачайте и установите с:
    echo     https://github.com/UB-Mannheim/tesseract/wiki
    echo.
    echo     При установке выберите языковые пакеты:
    echo     - Russian
    echo     - English
    echo.
    echo     После установки добавьте путь к Tesseract в PATH:
    echo     Обычно: C:\Program Files\Tesseract-OCR
    echo.
    pause
    exit /b 1
) else (
    echo     Tesseract найден.
)

echo.
echo [3/4] Проверка языковых пакетов Tesseract...
tesseract --list-langs 2>nul | findstr /i "rus" >nul
if errorlevel 1 (
    echo [!] Русский языковой пакет не найден.
    echo     Переустановите Tesseract с пакетом Russian.
) else (
    echo     Русский язык: OK
)
tesseract --list-langs 2>nul | findstr /i "eng" >nul
if errorlevel 1 (
    echo [!] Английский языковой пакет не найден.
) else (
    echo     Английский язык: OK
)

echo.
echo [4/4] Проверка poppler (для PDF)...
where pdftoppm >nul 2>&1
if errorlevel 1 (
    echo [!] Poppler не найден (нужен для PDF).
    echo     Скачайте: https://github.com/oschwartz10612/poppler-windows/releases
    echo     Распакуйте и добавьте папку bin в PATH.
) else (
    echo     Poppler найден: OK
)

echo.
echo ============================================
echo   Установка завершена!
echo   Запуск: python -m ocr_app.app
echo   Или:    python src\ocr_app\app.py
echo ============================================
pause
