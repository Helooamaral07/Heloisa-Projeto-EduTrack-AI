# Arquitetura — EduTrack AI

## Visão geral

Stack 100% local, sem dependências SaaS:

```
┌───────────────────────────┐     HTTP/JSON      ┌──────────────────────────────┐
│  SPA Web (frontend_web/)  │  ───────────────▶  │  FastAPI (python_ai/web_app) │
│  HTML + CSS + JS puro     │  ◀───────────────  │  Auth · CRUD · Dashboard · IA│
│  Chart.js (CDN)           │                    └───────────────┬──────────────┘
└───────────────────────────┘                                    │
                                                ┌────────────────┼─────────────────┐
                                                ▼                ▼                 ▼
                                        ┌─────────────┐  ┌──────────────┐  ┌──────────────┐
                                        │ SQLite      │  │ app.py       │  │ insights_ai  │
                                        │ local.db    │  │ progresso    │  │ Claude API + │
                                        │             │  │ (ponderado)  │  │ fallback     │
                                        └─────────────┘  └──────────────┘  └──────────────┘
```

## Componentes

| Componente | Responsabilidade |
|-----------|------------------|
| `frontend_web/` | SPA com seções (Dashboard, Disciplinas, Tarefas, Insights), tema, gráficos, refresh ao salvar. |
| `python_ai/web_frontend.py` | Serve a SPA (`/`, `/web`) e monta a API. |
| `python_ai/web_app.py` | Endpoints: autenticação JWT, CRUD de `subjects`/`academic_tasks`, dashboard, insights. |
| `python_ai/app.py` | Cálculo de progresso por disciplina (simples) e geral (ponderado por carga horária). |
| `python_ai/insights_ai.py` | Geração de recomendações via Claude API, com fallback heurístico determinístico. |
| `local.db` (SQLite) | Persistência local isolada por `user_id`. |

## Modelo de dados

### `users`
`id` (PK) · `email` (único) · `password_hash` (PBKDF2) · `password_reset_token` ·
`password_reset_expires_at` · `created_at` · `updated_at`

### `subjects`
`id` (PK, `sub_*`) · `user_id` (FK) · `name` · `professor` · `load_hours` ·
`description` · `start_date` · `end_date` · `created_at` · `updated_at`

### `academic_tasks`
`id` (PK, `task_*`) · `user_id` (FK) · `subject_id` (FK) · `title` · `description` ·
`due_date` · `status` (`pending`/`in_progress`/`completed`) · `estimated_minutes` ·
`actual_minutes` · `created_at` · `updated_at`

## Cálculo de progresso

- **Por disciplina:** `progress_percent = concluídas / total × 100`.
- **Geral ponderado:** média dos progressos das disciplinas, **ponderada pela carga horária**
  (`load_hours`). Sem carga informada, usa peso uniforme (média simples). Disciplinas com
  maior carga influenciam mais o indicador agregado.

## Insights por IA (estimado × real)

1. A API agrega, por disciplina, a soma de `estimated_minutes` e `actual_minutes`.
2. `insights_ai.generate_insights()` decide a fonte:
   - **`ai`** — há `ANTHROPIC_API_KEY`: chama a Claude API (`claude-opus-4-8`) pedindo um
     array JSON de recomendações em PT-BR.
   - **`heuristic`** — sem chave ou em caso de falha: recomendações determinísticas locais.
   - **`none`** — sem dados de tempo: orienta o usuário a registrar tempos.
3. A resposta sempre traz `source`, garantindo transparência na UI.

O provedor de IA é isolado em `insights_ai.py` — trocar de modelo/provedor não afeta o resto.

## Decisões-chave

Ver `openspec/changes/migrate-to-local-vscode-stack/design.md` para o registro completo
de decisões, alternativas consideradas e riscos/mitigações.

## Segurança

- Senhas: PBKDF2-HMAC-SHA256 (100k iterações) + salt por usuário.
- Sessão: JWT HS256 assinado com `EDUTRACK_JWT_SECRET`; expira em 24h.
- Isolamento: toda query filtra por `user_id` extraído do token.
- Segredos só em variáveis de ambiente (`.env`, git-ignored).
