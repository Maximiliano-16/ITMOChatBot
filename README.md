# ITMO Helper Chat Bot

Telegram-бот для помощи абитуриенту в выборе магистерских программ «AI» и «AI Product» ИТМО и планировании обучения на основе учебных планов, FAQ, карьерных рекомендаций и вопросов вступительного экзамена.

## Основные возможности

- Парсинг HTML-страниц и PDF-документов с учебными планами и дополнительной информацией.
- Семантический поиск по текстам с помощью SentenceTransformers + FAISS.
- Генерация связных ответов через SberGPT/GigaChat API.
- Интеграция с Telegram (aiogram или python-telegram-bot).

## Требования

- Python 3.8+
- pip-зависимости, описанные в `requirements.txt`
- Доступ в Интернет для скачивания PDF и вызовов SberGPT API

## Установка и настройка

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/your-org/itmo_master_bot.git
   cd itmo_master_bot
   ```

2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux/macOS
   venv\Scripts\activate    # Windows
   pip install -r requirements.txt
   ```

3. Добавьте переменные окружения в файл `.env`:
   ```ini
   TELEGRAM_BOT_TOKEN=ваш_токен
   SBER_API_KEY=ваш_api_ключ
   ```

4. При необходимости скорректируйте `config.yaml`:
   ```yaml
   data_dir: data
   model_name: sberbank-ai/sbert_large_nlu_ru
   top_k: 5
   ```

## Подготовка данных

1. **Парсинг HTML**
   ```bash
   python scripts/parse_html.py
   ```
   Результат: `data/raw/html_sections.json`.

2. **Скачивание PDF**
   ```bash
   python scripts/download_pdfs.py
   ```
   Результат: PDF-файлы в `data/raw/pdfs/`.

3. **Извлечение текста из PDF**
   ```bash
   python scripts/extract_pdf.py
   ```
   Результат: `data/raw/pdf_texts.json`.

4. **Предобработка и чанкование** (опционально)
   ```bash
   python scripts/preprocess.py
   ```
   Результат: чанки в `data/processed/`.

5. **Построение FAISS-индекса**
   ```bash
   python scripts/build_index.py
   ```
   Результат: `data/index/faiss_index.bin` и `data/index/metadata.json`.

## Сервис QA Engine

В директории `qa_engine/`:

- `ingestion.py` — загрузка метаданных и текстов.
- `embedding.py` — класс `EmbeddingModel` для расчёта эмбеддингов.
- `search.py` — класс `SearchEngine` для поиска по FAISS.
- `generator.py` — формирование prompt и запросы к SberGPT API.

Пример использования:
```python
from qa_engine.search import SearchEngine
engine = SearchEngine(
    index_path='data/index/faiss_index.bin',
    metadata_path='data/index/metadata.json'
)
results = engine.search('Что входит в программу AI?')
for r in results:
    print(r['text'])
```

## Telegram-бот

В директории `bot/telegram_bot.py`:

- Обработка команд и текстовых сообщений.
- Вызов `qa_engine.generator.answer()` для генерации окончательного ответа.
- FSM для сбора дополнительных данных (если требуется).

Запуск:
```bash
python bot/telegram_bot.py
```

## Тестирование

Запустите юнит-тесты в директории `tests/`:
```bash
pytest tests/
```

## Контейнеризация (Docker)

При необходимости можно собирать Docker-образ по `Dockerfile`:
```bash
docker build -t itmo_master_bot .
docker run --env-file .env -v $(pwd)/data:/app/data itmo_master_bot
```


