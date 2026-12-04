# Dashboard de Controle de Sinistros

Projeto demonstrativo de análise operacional de sinistros, desenvolvido com Python, pandas, Matplotlib e Excel.

## Base demonstrativa

- **2.000 registros fictícios**
- **6 categorias de sinistro:** Colisão, Colisão 3ª, Roubo, Furto, Enchente e Roubo/Furto recuperado.
- **5 macrorregiões brasileiras** e as **27 UFs**.
- Período de abertura simulado: janeiro de 2025 a novembro de 2026.
- Campos operacionais: status, UF, região, cidade, canal de abertura, dias em aberto e prazo de SLA.

> **Aviso:** todos os registros são sintéticos e foram criados exclusivamente para demonstração e portfólio. Não representam ocorrências, segurados, empresas ou estatísticas reais. Os volumes por região e categoria são parâmetros simulados, não estimativas oficiais do mercado.

![Prévia do dashboard](./dashboard-preview.svg)

## Análises disponíveis

- Quantidade total de sinistros, em andamento, concluídos e negados.
- Distribuição por tipo de sinistro.
- Distribuição por macrorregião.
- Cruzamento entre tipo de sinistro e região.
- Evolução mensal das aberturas.
- Distribuição por status.
- Ranking das 10 UFs com maior volume.
- Indicadores de SLA quando a base contém os campos correspondentes.
- Exportação de base e resumos para Excel.

## Arquivos

- `dashboard_sinistros.py` — script de análise, gráficos e exportação.
- `Base_Sinistros_2000.csv` — base sintética com 2.000 registros; baixe o arquivo CSV disponibilizado separadamente para executar a demonstração.
- `dashboard-preview.svg` — prévia visual ilustrativa do painel.

## Tecnologias

Python, pandas, Matplotlib, openpyxl e Microsoft Excel.

## Como executar

Instale as dependências:

```bash
pip install pandas matplotlib openpyxl
```

Execute:

```bash
python dashboard_sinistros.py --entrada Base_Sinistros_2000.csv --saida Dashboard_Atualizado.xlsx
```

## Estrutura da base

Campos: `ID_Sinistro`, `Data_Abertura`, `Status`, `Tipo_Sinistro`, `UF`, `Região`, `Cidade`, `Canal_Abertura`, `Dias_Em_Aberto`, `Prazo_SLA_Dias` e `Dias_Para_Encerrar`.

A coluna `Região` é compatível com as cinco macrorregiões e o script também reconhece siglas de UFs para consolidar os dados regionalmente.

## Observação metodológica

As seis categorias são tratadas como classificações exclusivas nesta base de demonstração. “Colisão 3ª” representa ocorrências em que o segurado causa danos a terceiros. “Roubo/Furto recuperado” representa casos classificados como recuperados. Em uma base real, as regras de classificação devem ser alinhadas ao dicionário de dados e ao processo operacional da organização.
