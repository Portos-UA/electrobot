#!/usr/bin/env bash
set -e

# Визначаємо абсолютний шлях до папки проєкту
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE}")" && pwd)"
cd "$PROJECT_DIR"

echo "1. Створення віртуального середовища Python..."
python3 -m venv .venv

echo "2. Встановлення залежностей..."
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

echo "3. Перевірка файлу конфігурації..."
if [ ! -f "config.py" ]; then
    cp config.example.py config.py
    echo "Створено config.py з шаблону. Обов'язково впишіть туди свої токени!"
fi

echo "4. Налаштування cron (запуск о 01, 16, 31 та 46 хвилині щогодини з низьким пріоритетом)..."
CRON_CMD="1,16,31,46 * * * * nice -n 19 $PROJECT_DIR/.venv/bin/python $PROJECT_DIR/electrobot.py >> $PROJECT_DIR/bot.log 2>&1"

# Оновлюємо або додаємо запис у crontab без дублювання
(crontab -l 2>/dev/null | grep -Fv "$PROJECT_DIR/electrobot.py"; echo "$CRON_CMD") | crontab -

echo "✅ Встановлення завершено!"
echo "Не забудьте заповнити токени командою: nano $PROJECT_DIR/config.py"
