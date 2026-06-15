# Referência da API — EduTrack AI

Base URL local: `http://localhost:8000`
Swagger interativo: `http://localhost:8000/docs`

Todos os endpoints de dados exigem o header `Authorization: Bearer <token>`.
Os dados são isolados por usuário (`user_id` extraído do token).

## Saúde

### `GET /health`
Retorna `{ "status": "ok", "generated_at": "...", "ai_enabled": true|false }`.
`ai_enabled` indica se há `ANTHROPIC_API_KEY` configurada.

## Autenticação

### `POST /auth/register`
Body: `{ "email", "password" (≥6) }` → `{ ok, token, user }`. Erros: 400 email inválido, 409 já existe.

### `POST /auth/login`
Body: `{ "email", "password" }` → `{ ok, token, user }`. Erro: 401 credenciais inválidas.

### `POST /auth/forgot-password`
Body: `{ "email" }`. Token válido por 30 min.
- Com SMTP configurado (variáveis `SMTP_*`): envia o token por e-mail → `{ ok, delivery: "email", message }`.
- Sem SMTP (modo local): retorna o token na resposta → `{ ok, delivery: "local", reset_token, expires_at }`.

### `POST /auth/reset-password`
Body: `{ "email", "token", "new_password" (≥6) }` → `{ ok }`. Erros: 400 token inválido/expirado, 404 usuário.

## Disciplinas (`subjects`)

### `POST /subjects`
Body: `{ "name"*, "professor"?, "load_hours"?, "description"?, "start_date"?, "end_date"?, "subject_id"? }`.
O `id` é gerado automaticamente (`sub_*`) se não enviado. → `{ ok, subject_id, subject }`.

### `GET /subjects?search=<termo>`
Lista as disciplinas do usuário; `search` filtra por nome/professor/descrição. → `{ items: [...] }`.

### `PUT /subjects/{id}`
Atualiza campos enviados (parcial). → `{ ok, subject }`. Erro: 404.

### `DELETE /subjects/{id}`
Exclui a disciplina e suas tarefas (cascata). → `{ ok }`. Erro: 404.

## Tarefas (`academic_tasks`)

### `POST /academic_tasks`
Body: `{ "subject_id"*, "title"*, "status"? (default pending), "due_date"?, "estimated_minutes"?, "actual_minutes"?, "description"?, "task_id"? }`.
O `id` é gerado automaticamente (`task_*`). → `{ ok, task_id, task }`. Erros: 400 status/título, 404 subject.

### `GET /academic_tasks`
Filtros (query): `status`, `subject_id`, `due_date_from`, `due_date_to`, `q` (texto). → `{ items: [...] }`.

### `PUT /academic_tasks/{id}`
Atualiza campos enviados (parcial), incluindo `status`. → `{ ok, task }`. Erro: 404.

### `DELETE /academic_tasks/{id}`
Exclui a tarefa. → `{ ok }`. Erro: 404.

## Dashboard

### `GET /dashboard/progress`
Retorna:
```json
{
  "generated_at": "...",
  "subjects": [{ "subject_id", "subject_name", "load_hours", "total_tasks", "completed_tasks", "progress_percent" }],
  "overall_progress_percent": 0.0,
  "weighted_progress_percent": 0.0,
  "time_spent_chart": [{ "subject_id", "subject_name", "actual_minutes" }]
}
```

## Insights de IA

### `GET /insights`
Retorna:
```json
{
  "generated_at": "...",
  "source": "ai" | "heuristic" | "none",
  "model": "claude-opus-4-8",        // presente quando source == "ai"
  "items": [{ "subject_id", "subject_name", "estimated_minutes", "actual_minutes", "delta_percent" }],
  "recommendations": ["...", "..."]
}
```
`source` indica como as recomendações foram geradas (IA, heurística ou ausência de dados).
