# Configurar envio de e-mail (Gmail)

O EduTrack AI envia o token de recuperação de senha por e-mail via SMTP. Com o Gmail,
o processo leva ~2 minutos. Por segurança, as credenciais ficam **apenas no `.env`**
(arquivo já criado e fora do controle de versão).

## Passo a passo

### 1. Ative a verificação em 2 etapas
Em https://myaccount.google.com/security → "Verificação em duas etapas" → ative.
(É obrigatório para gerar senhas de app.)

### 2. Gere uma "Senha de app"
Acesse https://myaccount.google.com/apppasswords
- Dê um nome (ex.: "EduTrack AI") e clique em **Criar**.
- O Google mostra uma senha de **16 caracteres** (ex.: `abcd efgh ijkl mnop`).
- Copie-a (pode remover os espaços).

### 3. Preencha o arquivo `.env` (na raiz do projeto)
```ini
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=seu_email@gmail.com
SMTP_PASSWORD=abcdefghijklmnop      # a senha de app (16 caracteres)
SMTP_FROM=seu_email@gmail.com
```

### 4. Teste o envio (opcional, recomendado)
Na raiz do projeto:
```bash
python -m python_ai.send_test_email           # envia para o próprio e-mail
# ou
python -m python_ai.send_test_email outro@email.com
```
Deve aparecer: `✓ E-mail de teste enviado com sucesso`.

### 5. Reinicie o servidor
```bash
uvicorn python_ai.web_frontend:app --reload --port 8000
```

Pronto. Agora, na tela "Recuperar", o token será **enviado ao e-mail** informado
(resposta `delivery: "email"`) em vez de aparecer na tela.

## Solução de problemas
- **`✗ Falha ao enviar`** → confira se usou a *senha de app* (não a senha normal) e se a
  verificação em 2 etapas está ativa.
- **Não chegou** → verifique a pasta de **spam**.
- **Quer voltar ao modo local** (token na tela) → deixe `SMTP_USER`/`SMTP_PASSWORD` em branco no `.env`.

> Observação: enquanto o `.env` tiver os valores de exemplo (`seu_email@gmail.com` /
> `cole_aqui_a_senha_de_app`), o app continua em **modo local** e mostra o token na tela.
