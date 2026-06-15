## ADDED Requirements

### Requirement: Cadastro de usuário
O sistema SHALL permitir o cadastro de um usuário com email e senha, armazenando a senha
apenas como hash PBKDF2 e retornando um token JWT de sessão.

#### Scenario: Cadastro bem-sucedido
- **WHEN** o usuário envia um email válido e senha com 6+ caracteres ainda não cadastrados
- **THEN** o sistema cria o usuário, retorna `token` JWT e os dados do usuário sem expor a senha

#### Scenario: Email já cadastrado
- **WHEN** o usuário tenta cadastrar um email que já existe
- **THEN** o sistema retorna erro 409 e não cria duplicata

#### Scenario: Email inválido
- **WHEN** o email não contém `@`
- **THEN** o sistema retorna erro 400

### Requirement: Login de usuário
O sistema SHALL autenticar o usuário por email e senha e emitir um JWT válido por 24 horas.

#### Scenario: Login válido
- **WHEN** email e senha conferem com um usuário existente
- **THEN** o sistema retorna `token` JWT e os dados do usuário

#### Scenario: Credenciais inválidas
- **WHEN** email não existe ou a senha está incorreta
- **THEN** o sistema retorna erro 401

### Requirement: Sessão protegida por JWT
O sistema SHALL exigir um JWT válido no header `Authorization: Bearer` para todos os
endpoints de dados e SHALL isolar os dados por `user_id`.

#### Scenario: Acesso sem token
- **WHEN** uma requisição a um endpoint protegido não traz header `Authorization` válido
- **THEN** o sistema retorna erro 401

#### Scenario: Isolamento por usuário
- **WHEN** um usuário consulta disciplinas ou tarefas
- **THEN** o sistema retorna apenas os registros cujo `user_id` é o do token

### Requirement: Recuperação de senha
O sistema SHALL permitir solicitar um token de redefinição e redefinir a senha com esse token.

#### Scenario: Geração de token
- **WHEN** o usuário solicita recuperação para um email existente
- **THEN** o sistema gera um token de redefinição com expiração de 30 minutos

#### Scenario: Redefinição com token válido
- **WHEN** o usuário envia email, token válido não expirado e nova senha
- **THEN** o sistema atualiza o hash da senha e invalida o token

#### Scenario: Token inválido ou expirado
- **WHEN** o token não confere ou já expirou
- **THEN** o sistema retorna erro 400 e não altera a senha
