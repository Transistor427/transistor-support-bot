# Transistor Support Bot

Локальный Telegram-бот техподдержки Z-Bolt на базе RAG + Ollama.

## Возможности

- Ответы на вопросы клиентов по руководствам, wiki и истории поддержки
- Гибридный режим: автоответ + эскалация к оператору
- Полностью локальная LLM (без облака)

## Требования

- Python 3.11+
- [Ollama](https://ollama.com)
- NVIDIA GPU 8+ ГБ VRAM (рекомендуется)

## Быстрый старт

```bash
# 1. Модели Ollama
ollama pull t-tech/T-lite-it-2.1:q4_K_M
ollama pull nomic-embed-text

# 2. Зависимости
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 3. Конфигурация
copy .env.example .env
# Заполните TELEGRAM_BOT_TOKEN и OPERATOR_CHAT_ID

# 4. Данные
# Положите PDF в data/manuals/
# Экспорт Telegram — в data/telegram_exports/

# 5. Индексация
python scripts/build_index.py

# 6. Запуск бота
python -m bot.main
```

## Структура

```
bot/       — Telegram-бот и эскалация
rag/       — поиск и промпты
ingest/    — загрузка PDF, wiki, Telegram
scripts/   — сборка индекса
data/      — исходные данные и ChromaDB
```

## Источники знаний

| Источник | Папка / способ | Приоритет |
|----------|----------------|-----------|
| Руководства | `data/manuals/` | Высокий |
| Wiki | `wiki.z-bolt.ru` (краулер) | Высокий |
| История Telegram | `data/telegram_exports/` | Средний |

## Лицензия

Proprietary — Z-Bolt
