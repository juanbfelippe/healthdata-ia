# Base de Conhecimento

## Estrutura dos dados

### atendimentos.csv
Campos:
- `id_atendimento`
- `data`
- `setor`
- `convenio`
- `tipo_atendimento`
- `valor_faturamento`

### faturamento.csv
Campos:
- `data`
- `setor`
- `convenio`
- `valor`

### indicadores.csv
Contém indicadores pré-calculados para a demonstração.

## Dimensões disponíveis
- Setor
- Convênio
- Tipo de atendimento
- Data

## Métricas disponíveis
- Quantidade de atendimentos
- Média diária
- Faturamento
- Ranking por setor
- Ranking por convênio
- Ranking por tipo

## Dados não disponíveis
- Diagnósticos
- Medicamentos
- Prontuários
- Nomes de pacientes
- CPF
- Dados clínicos individuais
- Índice de satisfação

## Regra de segurança
Uma pergunta sobre qualquer dado não disponível deve receber uma resposta informando que a base não possui essa informação.
