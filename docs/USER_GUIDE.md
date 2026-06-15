# Guia do Usuário — EduTrack AI

## 1. Acesso

Abra **http://localhost:8000**.

- **Criar conta:** aba "Criar conta" → email + senha (mínimo 6 caracteres). Após criar, você é levado à tela de **login** para entrar.
- **Entrar:** aba "Entrar" → email + senha.
- **Recuperar senha:** aba "Recuperar" → clique em "Enviar instruções". Com servidor de e-mail configurado (SMTP), o token chega no seu e-mail; sem ele (modo local), o token é exibido na própria tela. Informe o token e a nova senha.

Após entrar, você cai no **Dashboard**.

## 2. Navegação

A barra lateral tem três seções, **cada uma independente**:

| Seção | O que faz |
|-------|-----------|
| **Dashboard** | KPIs, progresso por disciplina, gráficos e **Insights com IA**. |
| **Disciplinas** | Criar, editar, excluir e buscar disciplinas. |
| **Tarefas** | Criar, editar, concluir, excluir e filtrar tarefas. |

No celular, toque no botão de menu para abrir a navegação.

## 3. Disciplinas

1. Em **Disciplinas**, clique em **“+ Nova disciplina”**.
2. Preencha nome (obrigatório), professor, carga horária, datas e descrição.
3. Clique em **Salvar** — a tela é **atualizada automaticamente** e a disciplina aparece na lista.
4. Use **Editar** / **Excluir** em cada linha. Excluir uma disciplina remove também suas tarefas.

## 4. Tarefas

1. Em **Tarefas**, clique em **“+ Nova tarefa”** (é preciso ter ao menos uma disciplina).
2. Escolha a disciplina, defina o título, status, prazo e os **tempos estimado e real** (em minutos).
3. Salve — a lista, o dashboard e os insights são atualizados.
4. Botão **Concluir** marca a tarefa como concluída rapidamente.
5. Use os filtros (busca, status, disciplina) para encontrar tarefas.

> 💡 Registrar **tempo estimado e real** é o que alimenta os insights de IA.

## 5. Dashboard (com Insights)

- **Progresso ponderado:** considera a carga horária das disciplinas.
- **Progresso médio:** média simples entre disciplinas com tarefas.
- Gráficos de **tempo por disciplina**, **conclusão por disciplina** e **distribuição de tarefas**.
- **Insights com IA** (no fim do Dashboard): clique em **"Gerar insights"** para ver as
  recomendações personalizadas e a tabela **estimado × real** com o desvio (%). O selo indica a fonte:
  - **Gerado por IA** — quando há chave da Claude API configurada.
  - **Heurística local** — fallback automático (sem chave ou falha de rede).

## 6. Preferências

- **Tema claro/escuro:** botão de tema no topo (ou na barra lateral). A preferência é lembrada.
- **Sair:** botão de sair no topo ou na barra lateral.

## Jornada típica

Login → Dashboard → criar disciplina → criar tarefas com tempos → concluir tarefas →
acompanhar progresso no Dashboard → gerar Insights para priorizar estudos.
