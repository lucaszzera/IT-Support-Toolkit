"""Dashboard demonstrativo de sinistros: indicadores, gráficos e exportação Excel.
Uso: python dashboard_sinistros.py --entrada Base_Sinistros_2000.csv --saida Dashboard_Atualizado.xlsx
"""
import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

REQUIRED = ["ID_Sinistro", "Data_Abertura", "Status", "Tipo_Sinistro", "UF", "Região"]
UF_TO_REGION = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}
REGION_ORDER = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
TYPE_ORDER = ["Colisão", "Colisão 3ª", "Roubo", "Furto", "Enchente", "Roubo/Furto recuperado"]

def normalize_region(value):
    if pd.isna(value):
        return "Não informado"
    key = str(value).strip().upper()
    if key in UF_TO_REGION:
        return UF_TO_REGION[key]
    aliases = {"CENTRO OESTE": "Centro-Oeste", "CENTRO-OESTE": "Centro-Oeste",
               "NORTE": "Norte", "NORDESTE": "Nordeste", "SUDESTE": "Sudeste", "SUL": "Sul"}
    return aliases.get(key, str(value).strip())

def load_data(path):
    if path.lower().endswith(".csv"):
        df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    else:
        df = pd.read_excel(path, sheet_name="Base_Sinistros")
    missing = [col for col in REQUIRED if col not in df.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {missing}")
    df["Data_Abertura"] = pd.to_datetime(df["Data_Abertura"], errors="coerce")
    df["Região"] = df["Região"].apply(normalize_region)
    df["UF"] = df["UF"].astype(str).str.upper().str.strip()
    if df["ID_Sinistro"].duplicated().any():
        raise ValueError("A base contém IDs de sinistro duplicados.")
    return df

def add_sla(df):
    if {"Dias_Em_Aberto", "Prazo_SLA_Dias"}.issubset(df.columns):
        days = pd.to_numeric(df["Dias_Em_Aberto"], errors="coerce").fillna(0)
        if "Dias_Para_Encerrar" in df.columns:
            closed = df["Status"].isin(["Concluído", "Negado"])
            closed_days = pd.to_numeric(df["Dias_Para_Encerrar"], errors="coerce")
            days.loc[closed] = closed_days.loc[closed].fillna(days.loc[closed])
        deadline = pd.to_numeric(df["Prazo_SLA_Dias"], errors="coerce").fillna(0)
        df["SLA_Status"] = (days > deadline).map({True: "Estourado", False: "Dentro do prazo"})
    return df

def metrics(df):
    result = {
        "Total de sinistros": int(len(df)),
        "Em andamento": int((~df["Status"].isin(["Concluído", "Negado"])).sum()),
        "Concluídos": int((df["Status"] == "Concluído").sum()),
        "Negados": int((df["Status"] == "Negado").sum()),
        "Tipos de sinistro": int(df["Tipo_Sinistro"].nunique()),
        "Regiões representadas": int(df["Região"].nunique()),
        "UFs representadas": int(df["UF"].nunique()),
    }
    if "SLA_Status" in df.columns:
        result["Registros dentro do SLA (%)"] = round((df["SLA_Status"] == "Dentro do prazo").mean() * 100, 1)
    return result

def charts(df, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(18, 11))
    by_type = df["Tipo_Sinistro"].value_counts().reindex(TYPE_ORDER, fill_value=0)
    by_type.sort_values().plot(kind="barh", ax=axes[0, 0], title="Sinistros por tipo")
    by_region = df["Região"].value_counts().reindex(REGION_ORDER, fill_value=0)
    by_region.plot(kind="bar", ax=axes[0, 1], title="Sinistros por macrorregião")
    cross = pd.crosstab(df["Região"], df["Tipo_Sinistro"]).reindex(REGION_ORDER, fill_value=0)
    cross = cross.reindex(columns=TYPE_ORDER, fill_value=0)
    cross.plot(kind="bar", stacked=True, ax=axes[0, 2], title="Tipos de sinistro por região")
    monthly = df.dropna(subset=["Data_Abertura"]).groupby(df["Data_Abertura"].dt.to_period("M")).size()
    monthly.tail(12).plot(kind="line", marker="o", ax=axes[1, 0], title="Aberturas por mês")
    df["Status"].value_counts().sort_values().plot(kind="barh", ax=axes[1, 1], title="Sinistros por status")
    df["UF"].value_counts().head(10).sort_values().plot(kind="barh", ax=axes[1, 2], title="Top 10 UFs por volume")
    for ax in axes.flat:
        ax.set_xlabel("Quantidade de sinistros")
        ax.grid(axis="x", alpha=.2)
    axes[0, 2].set_ylabel("Quantidade de sinistros")
    plt.tight_layout()
    path = os.path.join(output_dir, "graficos_sinistros.png")
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path

def export_excel(df, kpis, output):
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Base_Sinistros")
        pd.DataFrame(kpis.items(), columns=["Indicador", "Valor"]).to_excel(writer, index=False, sheet_name="Indicadores")
        df["Tipo_Sinistro"].value_counts().reindex(TYPE_ORDER, fill_value=0).rename_axis("Tipo").reset_index(name="Quantidade").to_excel(writer, index=False, sheet_name="Resumo_Tipos")
        df["Região"].value_counts().reindex(REGION_ORDER, fill_value=0).rename_axis("Região").reset_index(name="Quantidade").to_excel(writer, index=False, sheet_name="Resumo_Regiao")
        pd.crosstab(df["Região"], df["Tipo_Sinistro"]).reindex(index=REGION_ORDER, fill_value=0).reindex(columns=TYPE_ORDER, fill_value=0).to_excel(writer, sheet_name="Regiao_x_Tipo")
        df["Status"].value_counts().rename_axis("Status").reset_index(name="Quantidade").to_excel(writer, index=False, sheet_name="Resumo_Status")
        df["UF"].value_counts().rename_axis("UF").reset_index(name="Quantidade").to_excel(writer, index=False, sheet_name="Resumo_UF")
        monthly = df.groupby(df["Data_Abertura"].dt.to_period("M")).size().rename("Quantidade").reset_index()
        monthly["Data_Abertura"] = monthly["Data_Abertura"].astype(str)
        monthly.to_excel(writer, index=False, sheet_name="Resumo_Mensal")
    wb = load_workbook(output)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.fill = PatternFill("solid", fgColor="17365D")
            cell.font = Font(color="FFFFFF", bold=True)
        for col in ws.columns:
            width = max(len(str(c.value or "")) for c in col) + 2
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(width, 14), 36)
    wb.save(output)

def main():
    parser = argparse.ArgumentParser(description="Dashboard demonstrativo de controle de sinistros")
    parser.add_argument("--entrada", required=True, help="Arquivo .xlsx ou .csv")
    parser.add_argument("--saida", default="Dashboard_Atualizado.xlsx")
    args = parser.parse_args()
    df = add_sla(load_data(args.entrada))
    kpis = metrics(df)
    export_excel(df, kpis, args.saida)
    image = charts(df, os.path.dirname(args.saida) or ".")
    print("Indicadores:")
    for name, value in kpis.items():
        print(f"- {name}: {value}")
    print(f"Excel gerado: {args.saida}")
    print(f"Gráficos: {image}")

if __name__ == "__main__":
    main()
