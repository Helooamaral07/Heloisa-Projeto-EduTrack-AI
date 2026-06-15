## ADDED Requirements

### Requirement: Criar tarefa acadêmica
O sistema SHALL permitir criar uma tarefa vinculada a uma disciplina do usuário, com título
(obrigatório), descrição, data prevista, status, tempo estimado e tempo real, gerando o
identificador automaticamente.

#### Scenario: Criação com ID automático
- **WHEN** o usuário envia uma tarefa com `title` e `subject_id` de uma disciplina sua
- **THEN** o sistema gera um id, persiste a tarefa vinculada ao usuário e a retorna

#### Scenario: Status inválido
- **WHEN** o status não é `pending`, `in_progress` ou `completed`
- **THEN** o sistema retorna erro 400

#### Scenario: Disciplina inexistente
- **WHEN** o `subject_id` não pertence ao usuário
- **THEN** o sistema retorna erro 404

### Requirement: Listar tarefas com filtros
O sistema SHALL listar as tarefas do usuário com filtros por status, disciplina, intervalo
de data prevista e busca textual em título/descrição.

#### Scenario: Filtro por status e disciplina
- **WHEN** o usuário fornece `status` e/ou `subject_id`
- **THEN** o sistema retorna apenas as tarefas que satisfazem os filtros

#### Scenario: Filtro por data e texto
- **WHEN** o usuário fornece intervalo de data e/ou termo de busca
- **THEN** o sistema retorna apenas as tarefas que correspondem aos critérios

### Requirement: Editar tarefa acadêmica
O sistema SHALL permitir editar título, descrição, data, status e tempos de uma tarefa do usuário.

#### Scenario: Atualização de status para concluída
- **WHEN** o usuário altera o status de uma tarefa para `completed`
- **THEN** o sistema persiste a mudança e o progresso da disciplina é recalculado

### Requirement: Excluir tarefa acadêmica
O sistema SHALL permitir excluir uma tarefa do usuário.

#### Scenario: Exclusão bem-sucedida
- **WHEN** o usuário exclui uma tarefa sua
- **THEN** o sistema remove a tarefa e retorna confirmação
