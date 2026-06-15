## ADDED Requirements

### Requirement: Progresso por disciplina
O sistema SHALL calcular, para cada disciplina do usuário, o total de tarefas, as tarefas
concluídas e o percentual de conclusão simples.

#### Scenario: Cálculo de percentual
- **WHEN** uma disciplina tem N tarefas das quais C estão `completed`
- **THEN** o sistema retorna `progress_percent` igual a `round(C / N * 100, 2)`

#### Scenario: Disciplina sem tarefas
- **WHEN** a disciplina não possui tarefas
- **THEN** o sistema retorna `total_tasks` 0 e `progress_percent` 0.0

### Requirement: Progresso ponderado por carga horária
O sistema SHALL calcular um progresso geral ponderado pela carga horária de cada disciplina,
de modo que disciplinas com maior carga influenciem mais o indicador agregado.

#### Scenario: Ponderação por carga
- **WHEN** existem disciplinas com cargas horárias distintas e progressos distintos
- **THEN** o sistema retorna um `weighted_progress_percent` cuja contribuição de cada disciplina é proporcional à sua carga horária

#### Scenario: Sem carga horária informada
- **WHEN** nenhuma disciplina possui carga horária
- **THEN** o sistema usa peso uniforme e retorna a média simples dos progressos

### Requirement: Dados para gráficos
O sistema SHALL fornecer dados agregados para os gráficos de tempo gasto por disciplina
(soma de tempo real) e de progresso por disciplina.

#### Scenario: Tempo por disciplina
- **WHEN** o usuário abre o dashboard
- **THEN** o sistema retorna, por disciplina, o total de `actual_minutes` registrado nas tarefas
