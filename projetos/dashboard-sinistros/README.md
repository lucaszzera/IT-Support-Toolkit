# Dashboard de Controle de Sinistros

Projeto demonstrativo de análise operacional e financeira de sinistros, desenvolvido com Python e Excel.

## Indicadores da demonstração

- **329 sinistros registrados**
- **R$ 1.500.000,00 pagos pela seguradora**
- **Ticket médio pago:** R$ 4.559,27 por sinistro

A demonstração pode utilizar nomes de seguradoras que atuam no mercado — **MAPFRE, Allianz, Porto Seguro e Pier** — apenas como categorias de identificação e comparação.

> **Aviso:** Este projeto possui finalidade exclusivamente demonstrativa e educacional. Todos os dados, registros, valores e indicadores são fictícios e não representam informações oficiais ou resultados reais das empresas mencionadas. Os nomes das seguradoras são utilizados apenas para contextualização do cenário. Este projeto não possui vínculo, parceria ou endosso das empresas citadas. Não são utilizados logotipos ou elementos de identidade visual das marcas.

![Prévia do dashboard](./dashboard-preview.svg)

## Recursos

- Base de sinistros com seguradora, status, tipo, região, oficina, regulador e datas.
- Indicadores de sinistros em andamento, concluídos e negados.
- Acompanhamento de SLA e tempo de encerramento.
- Valores estimados e valores efetivamente pagos.
- Gráficos por status, tipo, período, região e seguradora (quando a coluna estiver disponível).
- Consolidação territorial nas cinco macrorregiões brasileiras: Norte, Nordeste, Centro-Oeste, Sudeste e Sul; UFs também são reconhecidas automaticamente.
- Exportação de indicadores para Excel.

## Arquivos do projeto

- `dashboard_sinistros.py` — análise e geração de relatórios a partir de uma base Excel/CSV.
- `dashboard-preview.svg` — prévia visual do painel para visualização no GitHub.

## Tecnologias

- Python
- pandas
- NumPy
- Matplotlib
- openpyxl
- Microsoft Excel

## Como executar

Instale as dependências:

```bash
pip install pandas numpy matplotlib openpyxl
```

Execute com uma base Excel ou CSV que contenha as colunas esperadas:

```bash
python dashboard_sinistros.py --entrada sua_base.xlsx --saida Dashboard_Atualizado.xlsx
```

Para Excel, a planilha de origem deve se chamar `Base_Sinistros`.

## Estrutura esperada da base

Colunas obrigatórias: `ID_Sinistro`, `Data_Abertura`, `Status`, `Tipo_Sinistro`, `Região`, `Valor_Estimado_R$`, `Valor_Pago_R$`, `Dias_Em_Aberto`, `Prazo_SLA_Dias`.

Coluna `Região`: pode receber a macrorregião (Norte, Nordeste, Centro-Oeste, Sudeste ou Sul) ou a sigla da UF; o script consolida automaticamente as UFs nas cinco macrorregiões brasileiras.

Coluna opcional: `Seguradora`. Quando presente, o relatório também gera a distribuição de sinistros por seguradora. Os nomes MAPFRE, Allianz, Porto Seguro e Pier podem ser usados em uma base inteiramente fictícia.

## Observação sobre os valores

O indicador de R$ 1,5 milhão representa **pagamentos efetuados pela seguradora**. Não deve ser interpretado como faturamento, prêmio arrecadado ou valor estimado de indenizações.

## Próximas evoluções

- Filtros por seguradora e período.
- Indicadores por oficina e regulador.
- Alertas para sinistros com SLA vencido.
- Integração com Power BI.
