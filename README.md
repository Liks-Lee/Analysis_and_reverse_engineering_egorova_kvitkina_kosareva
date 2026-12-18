# Analysis_and_reverse_engineering_egorova_kvitkina_kosareva
Работа аппаратных прерываний (Егорова, Квиткина, Косарева 231-3211)

# Анимация аппаратных прерываний и исключений x86-64

Учебный проект на **[Manim Community](https://github.com/ManimCommunity/manim)**. Содержит две анимации, показывающие механизм передачи управления от процессора обработчикам событий через таблицу дескрипторов прерываний (IDT).

## Содержание проекта

| Файл | Сцена | Что демонстрируется |
|---|---|---|
| `timer_interrupt.py` | `TimerInterruptScene` | Аппаратное прерывание от Local APIC Timer: возникновение события, выбор вектора IDT, переход к обработчику и возврат |
| `page_fault.py` | `PageFaultScene` | Исключение Page Fault (`#PF`, vector `14 / 0x0E`): обращение к памяти, обнаружение ошибки трансляции, регистр `CR2`, обработчик и варианты завершения |

В анимациях также показаны соседние векторы IDT, смещения записей относительно `IDTR.base` и основные инструкции, связанные с обработкой события: `PUSH`, `MOV`, `JMP`, `CALL`, `RET`, `IRETQ`.

## Требования

- Windows 10/11 или другая ОС, поддерживаемая Manim Community.
- Python 3.12 (проект проверялся на Python 3.12.3).
- [uv](https://docs.astral.sh/uv/) - менеджер Python-проектов и виртуальных окружений.
- Manim Community `0.22.1` - устанавливается через зависимости проекта.

Для этих сцен LaTeX не требуется: математические формулы через `MathTex` не используются.

## Установка и подготовка

### 1. Установите Python

Установите Python 3.12 и убедитесь, что он доступен в терминале:

```powershell
python --version
```

### 2. Установите uv

В Windows PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Проверьте установку:

```powershell
uv --version
```

### 3. Скачайте проект

Клонируйте репозиторий:

```powershell
git clone https://github.com/Liks-Lee/Analysis_and_reverse_engineering_egorova_kvitkina_kosareva.git
```

Перейдите в папку проекта:

```powershell
cd <ИМЯ-ПАПКИ-ПРОЕКТА>
```

### 4. Установите зависимости

Если в репозитории находятся `pyproject.toml` и `uv.lock`, выполните:

```powershell
uv sync --no-install-project
```

Команда создаст виртуальное окружение `.venv` и установит зафиксированные зависимости проекта, не пытаясь собрать сам набор сцен как Python-пакет.

Если файлы `pyproject.toml` и `uv.lock` ещё не добавлены в репозиторий, создайте проект и добавьте Manim:

```powershell
uv init
uv add manim==0.22.1
```

## Запуск анимаций

Все команды выполняются из корневой папки проекта.

### 1. Аппаратное прерывание от таймера

```powershell
uv run --no-sync manim --disable_caching -pql timer_interrupt.py TimerInterruptScene
```

### 2. Исключение Page Fault

```powershell
uv run --no-sync manim --disable_caching -pql page_fault.py PageFaultScene
```

### Параметры запуска

- `uv run --no-sync` - запускает команду в виртуальном окружении проекта.
- `manim` - запускает Manim Community.
- `--disable_caching` - отключает использование кэша анимации для текущего рендеринга.
- `-p` - автоматически открывает готовое видео после рендеринга.
- `-q` - задаёт качество рендеринга.
- `l` - низкое качество, удобно для предварительной проверки.
- `h` - высокое качество для итогового видео.

Для итогового рендеринга замените `-pql` на `-pqh`:

```powershell
uv run --no-sync manim --disable_caching -pqh timer_interrupt.py TimerInterruptScene
uv run --no-sync manim --disable_caching -pqh page_fault.py PageFaultScene
```

Если видео нужно отрендерить без автоматического открытия, уберите параметр `-p`.

## Где находятся готовые видео

По умолчанию Manim сохраняет результаты в каталоге `media/videos/` внутри проекта. Видеофайлы распределяются по подпапкам в соответствии с именем Python-файла и выбранным качеством.

## Структура проекта

Ожидаемая структура корневой папки:

```text
interrupts-animation/
├── timer_interrupt.py
├── page_fault.py
├── interrupt_storyboard.py
├── interrupt_animation.py
├── CHANGES.md
├── test_storyboard.py
├── render_preview.py
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
└── media/
    └── videos/
```

`media/` создаётся Manim во время рендеринга. Добавлять готовые видео в GitHub-репозиторий необязательно: при необходимости их можно приложить отдельно к релизу проекта.

## Технические примечания

- В сцене таймера используется `0xEC` как пример вектора Local APIC Timer в рассматриваемой конфигурации Linux x86-64. Номер вектора может отличаться в других ОС и конфигурациях.
- В 64-битном режиме размер дескриптора IDT составляет 16 байт. Поэтому смещение записи вычисляется как `vector × 16`. Например, для `0x0E`: `IDTR.base + 0x0E0`.
- `IDTR.base` - база IDT в конкретной системе. В анимации показано смещение относительно этой базы, а не универсальный абсолютный адрес.
- Адрес записи IDT и адрес машинного кода обработчика - разные адреса.
- Анимации иллюстрируют общую последовательность обработки событий. Показанные фрагменты ассемблера не являются готовыми обработчиками прерываний для запуска на реальном процессоре.
- Назначение некоторых соседних векторов таймера зависит от конфигурации ядра и поддержки Hyper-V.

## Полезные ссылки

- [Manim Community - GitHub](https://github.com/ManimCommunity/manim)
- [Manim Community - документация](https://docs.manim.community/)
- [uv - документация](https://docs.astral.sh/uv/)



## Исправленная версия по замечаниям от 18.12.2026

Имена сцен не изменились. Для установки использован `uv sync --no-install-project`, чтобы не собирать учебный набор скриптов как пакет. Необходимо сохранить рядом с ними
файлы `interrupt_storyboard.py` и `interrupt_animation.py`: они содержат
общий сценарий и визуализатор. Для проверки расчётов без Manim:

```powershell
python -m unittest test_storyboard.py
```

Подробная таблица отработки замечаний, допущения и расшифровка макросов PUSH_GPRS /
POP_GPRS находятся в [CHANGES.md](CHANGES.md). В обновлённой версии IDTR.base,
адреса записей и точки входа заданы численно для конкретной учебной модели;
это условные, а не реальные адреса системы.

Для контрольного видео без Manim можно использовать альтернативный визуализатор
того же сценария. Требуются Pillow и FFmpeg в PATH:

```powershell
python -m pip install pillow
python render_preview.py --output-dir previews
```

Эти MP4 — предварительные видео, сгенерированные Pillow/FFmpeg. Для итогового
рендеринга именно через Manim используйте команды `uv run --no-sync manim ...` выше.
