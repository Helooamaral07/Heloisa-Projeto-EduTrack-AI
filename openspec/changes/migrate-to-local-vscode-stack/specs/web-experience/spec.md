## ADDED Requirements

### Requirement: Navegação por seções separadas
O sistema SHALL apresentar a aplicação como uma SPA com seções independentes — Dashboard,
Disciplinas, Tarefas e Insights — navegáveis sem recarregar a página.

#### Scenario: Troca de seção
- **WHEN** o usuário seleciona uma seção na navegação
- **THEN** o sistema exibe apenas o conteúdo daquela seção e destaca o item ativo

### Requirement: Interface responsiva
O sistema SHALL adaptar o layout a telas de celular, tablet e desktop (mobile-first),
mantendo todos os controles utilizáveis em qualquer largura.

#### Scenario: Layout em tela estreita
- **WHEN** a largura da tela é típica de celular
- **THEN** a navegação e os formulários se reorganizam em coluna única sem quebra de layout

### Requirement: Refresh automático ao salvar formulário
O sistema SHALL atualizar automaticamente os dados exibidos na tela após salvar um
formulário (criação ou edição), sem ação manual do usuário.

#### Scenario: Salvar disciplina ou tarefa
- **WHEN** o usuário salva um formulário de disciplina ou tarefa
- **THEN** o sistema recarrega listas, dashboard e insights afetados e limpa o formulário

### Requirement: Feedback e estados de jornada
O sistema SHALL fornecer feedback claro (notificações de sucesso/erro), estados de carregamento
e estados vazios orientativos ao longo da jornada do usuário.

#### Scenario: Notificação de sucesso
- **WHEN** uma operação é concluída com êxito
- **THEN** o sistema exibe uma notificação temporária de sucesso

#### Scenario: Estado vazio
- **WHEN** uma lista não possui itens
- **THEN** o sistema exibe uma mensagem orientando o próximo passo

### Requirement: Tema claro/escuro acessível
O sistema SHALL oferecer alternância entre tema claro e escuro, persistindo a preferência
e mantendo contraste de texto legível.

#### Scenario: Alternar tema
- **WHEN** o usuário alterna o tema
- **THEN** o sistema aplica o tema escolhido e o mantém na próxima visita
