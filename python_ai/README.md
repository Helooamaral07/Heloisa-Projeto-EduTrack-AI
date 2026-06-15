# python_ai — Backend EduTrack AI

Backend local (FastAPI + SQLite) e lógica de métricas/IA.

## Módulos
- `web_frontend.py` — serve a SPA web (`/`, `/web`) e monta a API. **Ponto de entrada.**
- `web_app.py` — API: autenticação JWT, CRUD de `subjects`/`academic_tasks`, dashboard, insights.
- `app.py` — cálculo de progresso por disciplina (simples) e geral (ponderado por carga horária).
- `insights_ai.py` — insights via Claude API (Anthropic) com fallback heurístico determinístico.
- `tests/` — testes (`pytest`).

## Rodar (na raiz do projeto)
```bash
pip install -r python_ai/requirements.txt
uvicorn python_ai.web_frontend:app --reload --port 8000
```
- App: http://localhost:8000 · Swagger: http://localhost:8000/docs · Health: /health

## IA (opcional)
Defina `ANTHROPIC_API_KEY` no `.env` (ver `.env.example` na raiz) para insights com IA real.
Sem a chave, os insights usam a heurística local automaticamente.

## Testes
```bash
python -m pytest python_ai/tests -q
```

Detalhes de endpoints em [`../docs/API.md`](../docs/API.md) e arquitetura em
[`../docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md).
