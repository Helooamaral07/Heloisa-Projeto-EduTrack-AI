## 1. Limpeza da stack legada

- [ ] 1.1 Remover `backend_xano/` e `frontend_flutterflow/`
- [ ] 1.2 Remover specs soltas (`open_spec/`, `specs-openspec/`) e `docs/` antigo
- [ ] 1.3 Inicializar OpenSpec e registrar `openspec/project.md`

## 2. Backend — fundação e persistência

- [ ] 2.1 Tornar o schema SQLite idempotente (`CREATE TABLE IF NOT EXISTS`, sem DROP)
- [ ] 2.2 Adicionar `python-dotenv` e carregar `.env` no startup
- [ ] 2.3 Criar `.env.example` (`EDUTRACK_JWT_SECRET`, `ANTHROPIC_API_KEY`, `EDUTRACK_AI_MODEL`)
- [ ] 2.4 Adicionar `.gitignore` cobrindo `.env`, `local.db` e caches

## 3. Backend — autenticação

- [ ] 3.1 Cadastro, login e JWT (já existentes) revisados e isolados por `user_id`
- [ ] 3.2 Recuperação e redefinição de senha com token expirável

## 4. Backend — CRUD

- [ ] 4.1 Auto-gerar IDs (uuid4) em `subjects` e `academic_tasks` quando não informado
- [ ] 4.2 Adicionar `PUT /subjects/{id}` (edição de disciplina)
- [ ] 4.3 Adicionar `PUT /academic_tasks/{id}` (edição de tarefa)
- [ ] 4.4 Manter busca/filtros de disciplinas e tarefas

## 5. Backend — dashboard e métricas

- [ ] 5.1 Progresso simples por disciplina (`app.py`)
- [ ] 5.2 Progresso ponderado por carga horária
- [ ] 5.3 Dados de gráfico (tempo por disciplina) no `/dashboard/progress`

## 6. Backend — insights com IA

- [ ] 6.1 Criar `insights_ai.py` isolando o provedor (Claude API via SDK `anthropic`)
- [ ] 6.2 Fallback heurístico determinístico e marcação de `source`
- [ ] 6.3 Ligar `/insights` ao módulo, com agregação estimado × real

## 7. Frontend — SPA

- [ ] 7.1 App shell com sidebar e seções separadas (Dashboard, Disciplinas, Tarefas, Insights)
- [ ] 7.2 Tela de autenticação (login, cadastro, recuperação)
- [ ] 7.3 CSS responsivo (mobile-first) e tema claro/escuro persistente
- [ ] 7.4 Gráficos (pie/bar) no dashboard com fallback em tabela
- [ ] 7.5 Refresh automático ao salvar formulário; edição inline; toasts; estados vazios e de carregamento

## 8. Documentação

- [ ] 8.1 `README.md` principal
- [ ] 8.2 `docs/ARCHITECTURE.md`, `docs/API.md`, `docs/SETUP.md`, `docs/USER_GUIDE.md`

## 9. Qualidade e validação

- [ ] 9.1 Atualizar/rodar testes (`pytest`)
- [ ] 9.2 Subir `uvicorn` e validar fluxos no navegador
