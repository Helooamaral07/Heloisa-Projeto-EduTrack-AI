## ADDED Requirements

### Requirement: Criar disciplina
O sistema SHALL permitir criar uma disciplina com nome (obrigatório), professor, carga
horária, descrição, data de início e data de fim, gerando o identificador automaticamente.

#### Scenario: Criação com ID automático
- **WHEN** o usuário autenticado envia uma disciplina com `name` preenchido e sem informar id
- **THEN** o sistema gera um id único, persiste a disciplina vinculada ao `user_id` e a retorna

#### Scenario: Nome ausente
- **WHEN** o `name` está vazio
- **THEN** o sistema retorna erro 400

### Requirement: Listar e buscar disciplinas
O sistema SHALL listar as disciplinas do usuário e SHALL permitir busca textual por nome,
professor ou descrição.

#### Scenario: Listagem isolada por usuário
- **WHEN** o usuário lista disciplinas
- **THEN** o sistema retorna somente as disciplinas do próprio usuário, mais recentes primeiro

#### Scenario: Busca textual
- **WHEN** o usuário fornece um termo de busca
- **THEN** o sistema retorna apenas disciplinas cujo nome, professor ou descrição contêm o termo

### Requirement: Editar disciplina
O sistema SHALL permitir editar os campos de uma disciplina existente do usuário.

#### Scenario: Edição bem-sucedida
- **WHEN** o usuário envia atualização para uma disciplina sua
- **THEN** o sistema aplica as alterações, atualiza `updated_at` e retorna o registro atualizado

#### Scenario: Disciplina inexistente
- **WHEN** o id não pertence ao usuário
- **THEN** o sistema retorna erro 404

### Requirement: Excluir disciplina
O sistema SHALL permitir excluir uma disciplina e suas tarefas associadas.

#### Scenario: Exclusão em cascata
- **WHEN** o usuário exclui uma disciplina sua
- **THEN** o sistema remove a disciplina e todas as tarefas vinculadas a ela
