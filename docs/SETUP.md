# Setup — EduTrack AI

## Pré-requisitos
- Python 3.11+ (testado em 3.14)
- Navegador moderno
- (Opcional) Chave da Claude API para insights com IA real

## 1. Instalar dependências

```bash
pip install -r python_ai/requirements.txt
```

Dependências principais: `fastapi`, `uvicorn`, `pydantic`, `python-dotenv` e `anthropic`
(esta última usada apenas pelos insights de IA; o app funciona sem ela via fallback).

## 2. Configurar variáveis de ambiente (opcional, mas recomendado)

```bash
cp .env.example .env
```

Edite o `.env`:

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `EDUTRACK_JWT_SECRET` | Segredo para assinar tokens JWT. Troque por um valor aleatório. | `dev-secret-change-me` |
| `ANTHROPIC_API_KEY` | Chave da Claude API. Sem ela, os insights usam heurística. | *(vazio)* |
| `EDUTRACK_AI_MODEL` | Modelo usado nos insights. | `claude-opus-4-8` |
| `SMTP_HOST` / `SMTP_PORT` / `SMTP_USER` / `SMTP_PASSWORD` / `SMTP_FROM` | Envio do token de recuperação por e-mail. Sem isso, o token aparece na tela (modo local). | *(vazio)* |

> A chave da API nunca fica no código nem é versionada — apenas no `.env` (git-ignored).
> Obtenha uma chave em https://console.anthropic.com/.

## 3. Executar

Na **raiz do projeto**:

```bash
uvicorn python_ai.web_frontend:app --reload --port 8000
```

- App: http://localhost:8000
- Swagger (API): http://localhost:8000/docs
- Health check: http://localhost:8000/health  → `ai_enabled` indica se a IA está ativa.

## 4. Banco de dados

SQLite local em `python_ai/local.db`, criado automaticamente no primeiro start
(schema idempotente — não apaga dados existentes). Para "zerar", basta apagar o arquivo.

## 5. Testes

```bash
pip install pytest
python -m pytest python_ai/tests -q
```

## Solução de problemas

- **`ModuleNotFoundError: fastapi`** → rode o `pip install -r python_ai/requirements.txt`.
- **Gráficos não aparecem** → o Chart.js é carregado via CDN; sem internet, o dashboard
  mostra os números em barras/tabelas. A aplicação continua funcional.
- **Insights aparecem como "Heurística local"** → não há `ANTHROPIC_API_KEY` válida no `.env`,
  ou a chamada falhou; o app usa o fallback automaticamente.
