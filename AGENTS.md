# AGENTS.md

## Cursor Cloud specific instructions

### Services

| Service | Port | Command |
|---|---|---|
| FastAPI | 8001 (dynamic) | `source venv/bin/activate && export OPENAI_API_KEY=sk-dev-placeholder && python src/main.py` |
| Streamlit dashboard | 8501 | `source venv/bin/activate && streamlit run src/dashboard/app.py --server.port 8501 --server.headless true` |

### Lint / test

- **Tests:** `source venv/bin/activate && python test_system.py`
- **Lint:** No npm/py script; tools listed in `requirements.txt` (`flake8`, `black`, `mypy`).

### Dependency gotchas

- Use `requirements-light.txt` for faster setup, but also install **`optuna`** and **`psutil`** — they are imported at runtime but missing from the light requirements file.
- Set `OPENAI_API_KEY` (any non-empty placeholder works for local dev); `config/env_config.py` warns if it is missing.
- `/health` may return 503 when memory/disk usage is in the **warning** range; use `/config/check` or `POST /predict` for smoke tests.

### Port conflicts

Do not run alongside `ai-llm` Docker Postgres/Redis on the same ports if both stacks use defaults (5432, 6379).
