# OCR Распознавание

Десктопное приложение для распознавания текста из изображений, PDF и DjVu файлов на **русском** и **английском** языках. Аналог ABBYY FineReader с открытым исходным кодом.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green)
![Tesseract](https://img.shields.io/badge/OCR-Tesseract-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Возможности

- 🔍 **Распознавание текста** из изображений (PNG, JPG, TIFF, BMP, GIF, WebP)
- 📄 **Обработка PDF** — постраничное распознавание многостраничных PDF
- 📚 **Поддержка DjVu** — распознавание текста из DjVu файлов
- 🌐 **Два языка** — русский и английский (можно выбрать один или оба)
- 📂 **Drag & Drop** — перетащите файл прямо в окно программы
- 👁 **Предпросмотр** — просмотр загруженного документа перед распознаванием
- 💾 **Экспорт результатов** в TXT и DOCX (Word)
- 📋 **Копирование** текста в буфер обмена
- ⚡ **Фоновая обработка** — интерфейс не зависает при распознавании
- 📊 **Прогресс-бар** для многостраничных документов
- 🎛 **Настройки OCR** — выбор языка, режима сегментации, DPI

## Системные требования

- **ОС**: Windows 10/11 (64-bit)
- **Python**: 3.10 или новее
- **Tesseract OCR**: 5.x (рекомендуется) или 4.x

## Установка на Windows 11

### 1. Установите Python

Скачайте Python 3.10+ с [python.org](https://www.python.org/downloads/).

> ⚠️ При установке обязательно отметьте **"Add Python to PATH"**

### 2. Установите Tesseract OCR

Скачайте установщик с [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki):

1. Запустите установщик
2. В разделе **"Additional language data"** выберите:
   - ✅ Russian
   - ✅ English (обычно выбран по умолчанию)
3. Завершите установку
4. Добавьте Tesseract в PATH:
   - Откройте **Параметры → Система → О системе → Дополнительные параметры → Переменные среды**
   - В **PATH** добавьте: `C:\Program Files\Tesseract-OCR`

### 3. Установите Poppler (для PDF)

1. Скачайте Poppler для Windows: [poppler-windows releases](https://github.com/oschwartz10612/poppler-windows/releases)
2. Распакуйте архив (например, в `C:\poppler`)
3. Добавьте путь `C:\poppler\Library\bin` в PATH

### 4. Установите DjVuLibre (для DjVu, опционально)

1. Скачайте DjVuLibre: [djvu.sourceforge.net](http://djvu.sourceforge.net/djvulibre/)
2. Установите и добавьте в PATH

### 5. Установите приложение

```bash
# Клонируйте репозиторий
git clone https://github.com/asscol/ocr-app.git
cd ocr-app

# Запустите установщик (проверит все зависимости)
install_windows.bat

# Или установите вручную:
pip install -r requirements.txt
```

### Автоматическая установка

Запустите `install_windows.bat` — скрипт проверит все зависимости и установит пакеты Python.

## Запуск

```bash
# Из корня проекта:
python src/ocr_app/app.py

# Или, если установлен через pip:
ocr-app
```

## Сборка .exe

Для создания автономного исполняемого файла:

```bash
# Запустите скрипт сборки:
build_exe.bat

# Или вручную:
pip install pyinstaller
pyinstaller build_exe.spec --clean
```

Готовый файл: `dist/OCR_App.exe`

## Горячие клавиши

| Сочетание | Действие |
|-----------|----------|
| `Ctrl+O` | Открыть файл |
| `Ctrl+R` | Распознать текст |
| `Ctrl+S` | Экспорт в TXT |
| `Ctrl+Shift+S` | Экспорт в DOCX |
| `Ctrl+Q` | Выход |

## Настройки OCR

### Языки

| Режим | Описание |
|-------|----------|
| Русский + English | Распознавание обоих языков одновременно |
| Русский | Только русский язык |
| English | Только английский язык |

### Режимы сегментации (PSM)

| Режим | Описание |
|-------|----------|
| Автоматическая сегментация | По умолчанию, подходит для большинства документов |
| Одна колонка текста | Для документов с одной колонкой |
| Один блок текста | Для однородных блоков текста |
| Одна строка | Для одиночных строк |
| Одно слово | Для распознавания отдельных слов |

### DPI

Разрешение растеризации для PDF и DjVu (72–600 dpi). По умолчанию: 300 dpi.
Увеличение DPI повышает качество, но замедляет обработку.

## Структура проекта

```
ocr-app/
├── src/
│   └── ocr_app/
│       ├── __init__.py          # Версия пакета
│       ├── app.py               # Точка входа, запуск GUI
│       ├── main_window.py       # Главное окно приложения (PyQt6)
│       ├── ocr_engine.py        # Движок OCR (Tesseract)
│       ├── worker.py            # Фоновый поток обработки
│       └── export.py            # Экспорт в TXT/DOCX
├── requirements.txt             # Python зависимости
├── pyproject.toml               # Конфигурация проекта
├── install_windows.bat          # Скрипт установки для Windows
├── build_exe.bat                # Сборка .exe через PyInstaller
├── build_exe.spec               # Конфигурация PyInstaller
└── README.md                    # Документация
```

## Лицензия

MIT License
