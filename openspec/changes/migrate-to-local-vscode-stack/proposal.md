## Why

A especificação original do EduTrack AI dependia de ferramentas externas (FlutterFlow,
Xano) que vivem fora do VS Code e exigem contas SaaS. Para a entrega da atividade — que
precisa ser executável, versionável e auditável localmente — migramos para uma stack
100% local (FastAPI + SQLite + SPA web), guiada por OpenSpec. Além disso, o professor
apontou falhas a corrigir: responsividade, jornada do usuário, refresh ao salvar
formulários, ausência de documentação e insights que não usavam IA de verdade.

## What Changes

- **BREAKING:** Remoção de FlutterFlow e Xano. Frontend passa a ser uma SPA web servida
  pelo FastAPI; persistência passa a ser SQLite local.
- Autenticação local com email/senha (hash PBKDF2), JWT assinado (HS256) e recuperação de senha.
- CRUD completo de `subjects` e `academic_tasks` com **IDs gerados automaticamente** e
  **endpoints de edição (PUT)** — o usuário não digita mais IDs manualmente.
- Dashboard com **progresso ponderado por carga horária** (Python) e gráficos (pie/bar).
- **Insights com IA real** via Claude API (modelo `claude-opus-4-8`), comparando tempo
  estimado × real e gerando recomendações personalizadas, com **fallback heurístico**
  quando não há `ANTHROPIC_API_KEY`.
- Frontend redesenhado: **cada seção em sua própria view** (Dashboard, Disciplinas,
  Tarefas, Insights), responsivo (mobile-first), tema claro/escuro, **refresh automático
  da tela ao salvar**, toasts, estados vazios e edição inline.
- Documentação profissional (`docs/`) e specs vivas (OpenSpec).

## Capabilities

### New Capabilities
- `authentication`: cadastro, login, sessão JWT e recuperação de senha local.
- `subjects-management`: CRUD de disciplinas isolado por usuário.
- `academic-tasks-management`: CRUD de tarefas vinculadas a disciplinas, com tempo estimado/real e busca/filtros.
- `progress-dashboard`: cálculo de progresso (simples e ponderado por carga horária) e dados para gráficos.
- `ai-insights`: recomendações personalizadas via Claude API com fallback heurístico.
- `web-experience`: SPA responsiva, navegável por seções, com tema e refresh ao salvar.

### Modified Capabilities
<!-- Nenhuma capability OpenSpec pré-existente; este é o baseline inicial. -->

## Impact

- **Removido:** `backend_xano/`, `frontend_flutterflow/`, specs soltas (`open_spec/`, `specs-openspec/`).
- **Código:** `python_ai/web_app.py` (API + auth + CRUD + dashboard + insights),
  `python_ai/app.py` (métricas de progresso), novo `python_ai/insights_ai.py` (IA),
  `frontend_web/` (SPA: `index.html`, `styles.css`, `main.js`).
- **Dependências:** adiciona `anthropic` e `python-dotenv` a `requirements.txt`.
- **Config:** novo `.env.example` (`ANTHROPIC_JWT_SECRET`, `ANTHROPIC_API_KEY`, `EDUTRACK_AI_MODEL`).
- **Docs:** novo diretório `docs/`.
