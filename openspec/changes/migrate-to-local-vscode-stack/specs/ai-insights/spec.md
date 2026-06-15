## ADDED Requirements

### Requirement: Insights baseados em tempo estimado × real
O sistema SHALL agregar, por disciplina, o tempo estimado e o tempo real das tarefas e
SHALL produzir recomendações personalizadas a partir do desvio entre eles.

#### Scenario: Disciplina acima do tempo planejado
- **WHEN** o tempo real de uma disciplina excede o estimado
- **THEN** o sistema gera uma recomendação alertando o desvio percentual e sugerindo reorganização do cronograma

#### Scenario: Disciplina dentro ou abaixo do tempo planejado
- **WHEN** o tempo real é menor ou igual ao estimado
- **THEN** o sistema gera uma recomendação reconhecendo o bom desempenho

### Requirement: Geração por IA real com fallback
O sistema SHALL gerar as recomendações usando a Claude API quando `ANTHROPIC_API_KEY`
estiver configurada, e SHALL usar uma heurística determinística como fallback caso contrário
ou em caso de falha da API. A resposta SHALL indicar a fonte usada.

#### Scenario: IA disponível
- **WHEN** existe `ANTHROPIC_API_KEY` válida e há dados de tempo
- **THEN** o sistema chama a Claude API, retorna recomendações em linguagem natural e marca a fonte como `ai`

#### Scenario: IA indisponível
- **WHEN** não há chave configurada ou a chamada à API falha
- **THEN** o sistema retorna recomendações heurísticas e marca a fonte como `heuristic`, sem erro para o usuário

#### Scenario: Sem dados de tempo
- **WHEN** nenhuma tarefa possui tempo estimado/real
- **THEN** o sistema retorna orientação para registrar tempos a fim de habilitar recomendações
