# Dashboard de Controle de Sinistros

Projeto demonstrativo de análise operacional de sinistros, desenvolvido com Python, pandas, Matplotlib e Excel.

## Visão geral

- **2.000 registros sintéticos** de sinistros
- **27 UFs** distribuídas pelas cinco macrorregiões brasileiras
- **6 categorias:** Colisão, Colisão 3ª, Furto, Roubo, Enchente e Roubo/Furto recuperado
- Período simulado: janeiro de 2025 a novembro de 2026
- Indicadores operacionais e acompanhamento de SLA
- Sem valores pagos, ticket médio ou indicadores financeiros

> **Aviso:** todos os registros e indicadores são fictícios, criados exclusivamente para fins educacionais e de portfólio. Não representam estatísticas oficiais, dados de clientes ou resultados de seguradoras.

## Dashboard

![Prévia do dashboard](./dashboard-preview.svg)

A versão PNG em alta resolução é gerada pelo script e também foi disponibilizada para download.

## Análises disponíveis

- Quantidade de sinistros por tipo
- Quantidade por macrorregião
- Cruzamento entre tipo de sinistro e região
- Evolução mensal das aberturas
- Distribuição por status
- Ranking das 10 UFs com mais ocorrências
- KPIs de total registrado, concluídos, em andamento e UFs representadas

## Arquivos

- `dashboard_sinistros.py`: script para leitura da base, geração do dashboard PNG e exportação dos resumos para Excel.
- `dashboard-preview.svg`: prévia vetorial do painel.
A base CSV, o dashboard PNG em alta resolução e a planilha de resumos são disponibilizados como arquivos para download nesta conversa. Para executar o script, salve a base CSV na mesma pasta do código.

## Como executar

Instale as dependências:

```bash
pip install pandas matplotlib openpyxl
```

Execute:

```bash
python dashboard_sinistros.py --entrada Base_Sinistros_2000.csv --saida dashboard-sinistros.png --excel Resumo_Sinistros.xlsx
```

O script também aceita arquivo Excel com uma aba chamada `Base_Sinistros`.

## Regras de classificação regional

O script reconhece automaticamente as 27 siglas de UFs e consolida os registros nas cinco macrorregiões: Norte, Nordeste, Centro-Oeste, Sudeste e Sul.

## Tecnologias

Python • pandas • Matplotlib • openpyxl • Excel
