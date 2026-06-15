## Context

O EduTrack AI foi originalmente especificado sobre FlutterFlow (UI) + Xano (backend) +
Python. Essas plataformas são SaaS configuradas por UI, fora do VS Code, o que impede uma
entrega 100% local, versionável e reprodutível. A atividade exige executar, demonstrar e
auditar o app no próprio repositório. Restrições: rodar offline (exceto a chamada opcional
de IA), sem contas externas, e mantendo os nomes canônicos `users`/`subjects`/`academic_tasks`.

## Goals / Non-Goals

**Goals:**
- Stack única e local: FastAPI + SQLite + SPA web servida pelo próprio backend.
- Cobrir MVP + features intermediárias + insights com IA real.
- Corrigir os apontamentos do professor: responsividade, jornada do usuário, refresh ao
  salvar formulário, documentação.
- Insights gerados por LLM real (Claude API) com degradação graciosa para heurística.

**Non-Goals:**
- Deploy em nuvem, multi-tenant ou escalabilidade horizontal real.
- Push notifications e geração de PDF (ficam como evolução futura documentada).
- Reintroduzir qualquer dependência de FlutterFlow/Xano.

## Decisions

- **FastAPI + SQLite em vez de Xano.** FastAPI dá API tipada (Pydantic) e Swagger automático;
  SQLite é zero-config e versionável. Alternativa considerada: Flask + JSON em disco — descartada
  por não oferecer validação nem migrations simples.
- **SPA em HTML/CSS/JS puro em vez de FlutterFlow.** Sem etapa de build, abre direto no navegador,
  fácil de auditar. Alternativa: React/Vite — descartada por adicionar toolchain de build
  desnecessária ao escopo da atividade.
- **IDs gerados no servidor (uuid4).** Remove o atrito de o usuário digitar `subject_id`/`task_id`
  (apontamento de jornada do usuário). O corpo aceita id opcional para compatibilidade/seed.
- **Claude API (`claude-opus-4-8`) para insights, via SDK `anthropic`.** A chave vem de
  `ANTHROPIC_API_KEY` (env). Sem chave, cai em heurística determinística — o app nunca quebra.
  Alternativa: Gemini — preterida para manter um único provedor; a arquitetura isola o provedor
  em `insights_ai.py`, permitindo trocar de LLM no futuro sem afetar o restante.
- **JWT HS256 assinado localmente + PBKDF2 para senhas.** Sem libs pesadas; isolamento por `user_id`.
- **Refresh ao salvar via recarregamento de dados da view ativa** (re-fetch + re-render), não reload
  da página — preserva sessão e estado de navegação.

## Risks / Trade-offs

- [Chave de IA ausente em demonstração] → Fallback heurístico cobre o fluxo; UI sinaliza a fonte ("IA" vs "heurística").
- [Latência da chamada ao LLM trava a UI] → Chamada assíncrona no backend + estado de carregamento no frontend; timeout com fallback.
- [SQLite recriado no startup do MVP antigo apagava dados] → Schema passa a usar `CREATE TABLE IF NOT EXISTS` (migração idempotente, sem DROP).
- [Segredo exposto] → Chave somente em `.env` (git-ignored); `.env.example` documenta sem valores.
- [CDN do Chart.js offline] → Degradação: se o Chart.js não carregar, o dashboard exibe os números em tabela.

## Migration Plan

1. Remover `backend_xano/`, `frontend_flutterflow/`, `open_spec/`, `specs-openspec/`.
2. Evoluir schema SQLite para idempotente (sem DROP) preservando dados existentes.
3. Adicionar endpoints PUT e auto-ID no backend; manter contratos antigos compatíveis.
4. Adicionar `insights_ai.py` e ligar `/insights` ao Claude API com fallback.
5. Reescrever a SPA (`index.html`/`styles.css`/`main.js`) em views separadas.
6. Escrever `docs/` e specs OpenSpec.
7. Rodar testes (`pytest`), subir `uvicorn` e validar no navegador.

Rollback: como não há deploy, reverter é restaurar os arquivos via git/backup local.

## Open Questions

- Nenhuma bloqueante. Provedor de IA confirmado como Claude; chave fornecida posteriormente.
