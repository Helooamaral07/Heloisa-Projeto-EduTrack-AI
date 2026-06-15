# Contexto do Projeto — EduTrack AI

## Propósito
EduTrack AI é um assistente educacional personalizado para estudantes de cursos
técnicos/superiores que precisam gerenciar múltiplas disciplinas, tarefas e
progresso acadêmico, recebendo insights inteligentes gerados por IA.

## Stack (somente VS Code / local)
- **Backend:** Python 3.11+ com FastAPI.
- **Banco de dados:** SQLite local (`python_ai/local.db`).
- **Frontend:** SPA web em HTML/CSS/JS puro (sem framework de build), servida pelo backend.
- **IA:** Claude API (Anthropic) via SDK `anthropic`, com fallback heurístico determinístico.
- **Spec-Driven Development:** OpenSpec (`openspec/`).

> Decisão: ferramentas externas originais (FlutterFlow, Xano) foram **removidas**.
> Todo o ecossistema roda localmente dentro do VS Code, sem dependências de SaaS.

## Convenções
- Nomes canônicos do backend em **snake_case**: `users`, `subjects`, `academic_tasks`.
- Isolamento por usuário: toda consulta é filtrada por `user_id`.
- Contratos JSON estáveis entre backend e frontend.
- Segredos (chaves de API) somente em variáveis de ambiente — nunca no código.

## Status de status de tarefa
`pending` · `in_progress` · `completed`
