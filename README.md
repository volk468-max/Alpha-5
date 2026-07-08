# ALPHA OS Core v1.0 Clean

Чистая эталонная версия проекта без старых хвостов.

## Состав

- `app.py` — Streamlit interface
- `main.py` — console runner
- `engines/` — ядро модели
- `data/nvda_history.csv` — тестовые данные NVIDIA
- `version.json` — версия и build id
- `railway.json` — команда запуска для Railway

## Railway

Target port: `8080`

## Local run

```bash
python -m streamlit run app.py
```
