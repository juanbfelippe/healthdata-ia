# Base de Conhecimento — HealthData IA

## Objetivo
O HealthData IA auxilia na consulta e interpretação de indicadores operacionais de uma unidade hospitalar usando dados fictícios.

## Fontes
- `atendimentos.csv`: registros agregados de atendimentos.
- `faturamento.csv`: faturamento agregado por data, setor e convênio.
- `indicadores.csv`: indicadores calculados para a base.
- Esta base não contém nome, CPF, prontuário, diagnóstico ou qualquer dado pessoal de paciente.

## Indicadores
- Total de atendimentos: quantidade de registros de atendimento.
- Média diária de atendimentos: média de registros por dia.
- Atendimentos por setor: quantidade agrupada por setor.
- Atendimentos por convênio: quantidade agrupada por convênio.
- Atendimentos por tipo: quantidade agrupada por tipo de atendimento.
- Faturamento total: soma dos valores de faturamento.
- Faturamento por setor: soma do faturamento agrupado por setor.
- Faturamento por convênio: soma do faturamento agrupado por convênio.

## Regras do assistente
1. Use somente os dados disponíveis.
2. Não invente números.
3. Quando não houver informação suficiente, diga isso claramente.
4. Não faça diagnóstico, prescrição ou recomendação de tratamento.
5. Não solicite dados pessoais ou clínicos de pacientes.
6. Deixe claro que os dados desta demonstração são fictícios.
