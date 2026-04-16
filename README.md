# Kazakhstan Security Agent System

Система агентов безопасности для проверки кода на соответствие законодательству РК.

## Возможности

- Сканирование кода на уязвимости (Semgrep, Bandit)
- Проверка соответствия Закону РК о персональных данных
- Проверка криптографических стандартов КНБ
- LLM-анализ кода (локальные модели)
- Уведомления в Telegram
- Автоматический мониторинг репозиториев

---

# ПОДРОБНАЯ ИНСТРУКЦИЯ ПО ЗАПУСКУ

## ШАГ 1: Подготовка системы

### 1.1 Установите Python 3.11+

```bash
# Проверьте версию
python --version

# Если нет - скачайте с https://python.org
```

### 1.2 Установите Ollama (для LLM)

```bash
# Windows - скачайте с https://ollama.com
# или через winget
winget install Ollama.Ollama

# Linux/Mac
curl -fsSL https://ollama.com/install.sh | sh
```

### 1.3 Установите Semgrep (опционально)

```bash
pip install semgrep
```

---

## ШАГ 2: Клонирование и настройка

### 2.1 Клонируйте репозиторий

```bash
git clone https://github.com/your-repo/bug_check.git
cd bug_check
```

### 2.2 Создайте виртуальное окружение

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2.3 Установите зависимости

```bash
pip install -r requirements.txt
```

---

## ШАГ 3: Настройка .env

### 3.1 Скопируйте пример конфига

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

### 3.2 Отредактируйте .env файл

Откройте файл `.env` в текстовом редакторе и заполните значения:

```env
# LLM Configuration
LLM_ENDPOINT=http://localhost:11434
LLM_MODEL=qwen2.5-3b-instruct
LLM_API_KEY=

# Scanners
SEMGREP_ENABLED=true
BANDIT_ENABLED=true
CODEQL_ENABLED=false
LLM_REVIEW_ENABLED=true
SEVERITY_THRESHOLD=medium

# Telegram (см. инструкцию ниже)
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN
TELEGRAM_CHAT_IDS=YOUR_CHAT_ID

# Security
DATA_RESIDENCY=KZ
ALLOWED_REGIONS=KZ
```

---

## ШАГ 4: Настройка Telegram

### 4.1 Создание бота

1. Откройте Telegram
2. Найдите @BotFather
3. Отправьте `/newbot`
4. Введите имя бота (например: SecurityAgentBot)
5. Введите username бота (должен заканчиваться на Bot, например: my_security_agent_bot)
6. Скопируйте токен (строка вида: 1234567890:ABCdefGHIjklmnopqrstuvwxyz)
7. Добавьте токен в `.env`:

```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklmnopqrstuvwxyz
```

### 4.2 Получение Chat ID

1. Откройте вашего бота в Telegram и нажмите "Start"
2. Перейдите по адресу:
```
https://api.telegram.org/bot<ВАШ_ТОКЕН>/getUpdates
```
3. Найдите строку `"chat":{"id":1234567890`
4. Скопируйте число после `"id":` - это ваш Chat ID
5. Добавьте в `.env`:

```
TELEGRAM_CHAT_IDS=1234567890
```

### 4.3 Тест Telegram

```bash
python telegram_notifier.py
```

---

## ШАГ 5: Запуск LLM

### 5.1 Запустите Ollama

```bash
# В другом терминале
ollama serve
```

### 5.2 Загрузите модель (первый раз)

```bash
ollama pull qwen2.5-3b-instruct
```

### 5.3 Проверьте работу

```bash
curl http://localhost:11434/api/tags
```

Должен вернуть JSON со списком моделей.

---

## ШАГ 6: Добавление репозитория для проверки

### 6.1 Добавьте в config.yaml

Откройте `config.yaml` и добавьте репозиторий:

```yaml
repositories:
  - name: my-project
    path: repos/my-project
    url: https://github.com/your-team/your-repo
    branch: main
    languages:
      - python
      - javascript
```

### 6.2 Клонируйте репозиторий

```bash
mkdir -p repos
git clone https://github.com/Distales/Test_Error repos/Test_Error
```

---

## ШАГ 7: Запуск сканирования

### 7.1 Ручной запуск

```bash
python run_scan.py
```

Вывод:
```
============================================================
Kazakhstan Security Agent - Scanning Repository
============================================================

[DIR] Scanning repository: my-project
   Path: repos/my-project
   Languages: ['python', 'javascript']

[AI] Initializing Local LLM (Qwen 2.5 3B)...

[SCAN] Configuring security scanners...

[START] Starting security scan of my-project...

============================================================
[REPORT] SCAN RESULTS
============================================================
Total findings: ...
...

[OK] Scan completed!
```

### 7.2 Автоматический мониторинг

```bash
python watch_repo.py
```

Это будет проверять репозиторий каждые N часов (настройте в config.yaml).

---

## ШАГ 8: Просмотр результатов

### 8.1 Отчеты

Отчеты сохраняются в папку `reports/`:

```bash
ls reports/
```

### 8.2 Формат JSON

```bash
cat reports/scan_my-project_20260416_123456.json
```

---

## Полная структура .env

```env
# ============================================
# LLM (Ollama - 8GB RAM limit)
# ============================================
LLM_ENDPOINT=http://localhost:11434
LLM_MODEL=qwen2.5-3b-instruct
LLM_API_KEY=

# ============================================
# Scanners
# ============================================
SEMGREP_ENABLED=true
BANDIT_ENABLED=true
CODEQL_ENABLED=false
LLM_REVIEW_ENABLED=true
SEVERITY_THRESHOLD=medium
SEMGREP_RULES_PATH=./rules/semgrep
TARGET_LANGUAGES=python,javascript,php,go,rust

# ============================================
# Knowledge Base
# ============================================
KB_DB_HOST=localhost
KB_DB_PORT=5432
KB_DATABASE=knowledge_base
KB_USER=postgres
KB_PASSWORD=your_password

# ============================================
# Telegram
# ============================================
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_IDS=chat_id1,chat_id2

# ============================================
# Security
# ============================================
DATA_RESIDENCY=KZ
ALLOWED_REGIONS=KZ
```

---

## Troubleshooting

### Ошибка: "UnicodeEncodeError"

В Windows консоли:
```bash
chcp 65001
set PYTHONIOENCODING=utf-8
```

### Ошибка: "Semgrep not installed"

```bash
pip install semgrep
```

### Ошибка: "LLM not reachable"

```bash
# Проверьте что Ollama запущен
ollama serve

# Проверьте модель
ollama list
```

### Ошибка: "Config.yaml syntax error"

Убедитесь что файл в UTF-8 кодировке.

---

## Структура проекта

```
LLM_Bug_check_v1/
├── src/
│   ├── agents/           # LLM клиент
│   ├── scanners/        # Сканеры кода
│   ├── orchestration/   # Оркестрация агентов
│   └── knowledge_base/   # База знаний
├── config/
│   └── orchestration.yaml
├── rules/
│   └── kz-pdp.yaml     # Правила Semgrep
├── repos/              # Репозитории для проверки
├── reports/            # Отчеты сканирования
├── run_scan.py         # Основной скрипт
├── telegram_notifier.py # Telegram бот
├── watch_repo.py       # Мониторинг
├── config.yaml        # Конфиг репозиториев
├── .env               # Переменные окружения
└── requirements.txt  # Зависимости
```

---

## Команды для быстрого запуска

```bash
# Активировать окружение
venv\Scripts\activate

# Запустить сканер
python run_scan.py

# Тест Telegram
python telegram_notifier.py
```

---

## Лицензия

MIT