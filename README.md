# EduTrack AI — Assistente Educacional Personalizado

> App web local que ajuda estudantes a rastrear disciplinas, registrar tarefas/estudos,
> visualizar progresso e receber **insights inteligentes gerados por IA**.

Projeto **EduTrack AI (v1.0)** — entrega 100% local, executável dentro do VS Code,
guiada por **Spec-Driven Development (OpenSpec)**.

![stack](https://img.shields.io/badge/stack-FastAPI%20%2B%20SQLite%20%2B%20SPA-6366f1)
![ia](https://img.shields.io/badge/IA-Claude%20API%20(fallback%20heur%C3%ADstico)-14b8a6)

---

## ✨ Destaques

- **Autenticação** local (cadastro, login, recuperação de senha) com JWT.
- **CRUD completo** de disciplinas (`subjects`) e tarefas (`academic_tasks`) — IDs gerados automaticamente.
- **Dashboard** com progresso por disciplina, **progresso ponderado por carga horária** e gráficos (barras/rosca).
- **Insights com IA real** (Claude API) comparando tempo estimado × real, com **fallback heurístico** automático.
- **SPA sofisticada e responsiva**: cada funcionalidade em sua própria seção, tema claro/escuro, refresh ao salvar, toasts e estados vazios.
- **Documentação viva**: specs OpenSpec em `openspec/` e docs em `docs/`.

> Decisão de arquitetura: as ferramentas externas da especificação original (FlutterFlow, Xano)
> foram **removidas**. Todo o ecossistema roda localmente, sem contas SaaS.

---

## 🚀 Início rápido

```bash
# 1. Instalar dependências
pip install -r python_ai/requirements.txt

# 2. (Opcional) Configurar IA real
cp .env.example .env        # depois edite .env e cole sua ANTHROPIC_API_KEY

# 3. Subir o servidor (na raiz do projeto)
uvicorn python_ai.web_frontend:app --reload --port 8000
```

Abra **http://localhost:8000** no navegador. A documentação interativa da API
(Swagger) fica em **http://localhost:8000/docs**.

> Sem `ANTHROPIC_API_KEY` o app funciona normalmente — os insights usam a heurística local.

---

## 🗂️ Estrutura do repositório

```
.
├── frontend_web/        # SPA web (HTML/CSS/JS): index.html, styles.css, main.js
├── python_ai/           # Backend FastAPI + lógica de IA e métricas
│   ├── web_app.py       # API: auth, CRUD, dashboard, insights
│   ├── web_frontend.py  # Serve a SPA + monta a API
│   ├── app.py           # Cálculo de progresso (simples e ponderado)
│   ├── insights_ai.py   # Insights via Claude API + fallback heurístico
│   └── tests/           # Testes (pytest)
├── openspec/            # Spec-Driven Development (proposal, design, specs, tasks)
├── docs/                # ARCHITECTURE, API, SETUP, USER_GUIDE
├── .env.example         # Variáveis de ambiente (modelo)
└── README.md
```

---

## 📚 Documentação

| Documento | Conteúdo |
|-----------|----------|
| [docs/SETUP.md](docs/SETUP.md) | Instalação, execução e configuração da IA |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Arquitetura, modelo de dados e decisões |
| [docs/API.md](docs/API.md) | Referência dos endpoints da API |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | Guia de uso da aplicação |
| [openspec/](openspec/) | Especificações vivas (OpenSpec) |

---

## 🧪 Testes

```bash
pip install pytest
python -m pytest python_ai/tests -q
```

---

## 🔐 Segurança

- Senhas armazenadas como hash **PBKDF2-HMAC-SHA256** com salt.
- Sessões via **JWT HS256**; todo dado é isolado por `user_id`.
- Segredos (chave de API, segredo do JWT) somente em variáveis de ambiente — `.env` é git-ignored.

---

## 🛣️ Evolução futura (documentada, fora do escopo atual)

- Notificações de prazo (push).
- Relatórios semanais em PDF gerados por Python.
- Cronômetro embutido para medir tempo real automaticamente.
