"""Dashboard demonstrativo de sinistros: indicadores, gráficos e exportação Excel.
Uso: python dashboard_sinistros.py --entrada base.xlsx --saida Dashboard_Atualizado.xlsx
"""
import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

REQUIRED = [
    "ID_Sinistro", "Data_Abertura", "Status", "Tipo_Sinistro", "Região",
    "Valor_Estimado_R$", "Valor_Pago_R$", "Dias_Em_Aberto", "Prazo_SLA_Dias"
]

UF_TO_REGION = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte",
    "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste",
    "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}
REGION_ORDER = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]

def normalize_region(value):
    if pd.isna(value):
        return "Não informado"
    label = str(value).strip()
    key = label.upper()
    if key in UF_TO_REGION:
        return UF_TO_REGION[key]
    aliases = {
        "CENTRO OESTE": "Centro-Oeste",
        "CENTRO-OESTE": "Centro-Oeste",
        "NORTE": "Norte",
        "NORDESTE": "Nordeste",
        "SUDESTE": "Sudeste",
        "SUL": "Sul",
    }
    return aliases.get(key, label)

def load_data(path):
    if path.lower().endswith(".csv"):
        df = pd.read_csv(path, sep=None, engine="python")
    else:
        df = pd.read_excel(path, sheet_name="Base_Sinistros")
    missing = [col for col in REQUIRED if col not in df.columns]
    if missing:
        raise ValueError(f"Colunas ausentes: {missing}")
    df["Data_Abertura"] = pd.to_datetime(df["Data_Abertura"], errors="coerce")
    df["Região"] = df["Região"].apply(normalize_region)
    for col in ["Valor_Estimado_R$", "Valor_Pago_R$", "Dias_Em_Aberto", "Prazo_SLA_Dias"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    return df

def add_sla(df):
    closed = df["Status"].isin(["Concluído", "Negado"])
    days = df["Dias_Em_Aberto"].copy()
    if "Dias_Para_Encerrar" in df:
        days.loc[closed] = pd.to_numeric(df.loc[closed, "Dias_Para_Encerrar"], errors="coerce").fillna(0)
    df["SLA_Status"] = (days > df["Prazo_SLA_Dias"]).map(
        {True: "Estourado", False: "Dentro do prazo"}
    )
    return df

def metrics(df):
    closed = df["Status"].isin(["Concluído", "Negado"])
    completed = df[df["Status"] == "Concluído"]
    paid = df["Valor_Pago_R$"].sum()
    result = {
        "Total de sinistros": len(df),
        "Em andamento": int((~closed).sum()),
        "Concluídos": int((df["Status"] == "Concluído").sum()),
        "Negados": int((df["Status"] == "Negado").sum()),
        "Valor pago pela seguradora (R$)": paid,
        "Ticket médio pago por sinistro (R$)": paid / len(df) if len(df) else 0,
        "Exposição estimada (R$)": df["Valor_Estimado_R$"].sum(),
        "Índice dentro do SLA": (df["SLA_Status"] == "Dentro do prazo").mean() if len(df) else 0,
        "Tempo médio de encerramento (dias)": (
            completed["Dias_Para_Encerrar"].mean()
            if "Dias_Para_Encerrar" in completed and len(completed) else 0
        ),
    }
    if "Seguradora" in df.columns:
        result["Quantidade de seguradoras"] = int(df["Seguradora"].nunique())
    return result

def charts(df, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(17, 10))
    df["Status"].value_counts().plot(kind="barh", ax=axes[0, 0], title="Sinistros por status")
    df["Tipo_Sinistro"].value_counts().plot(kind="bar", ax=axes[0, 1], title="Sinistros por tipo")
    monthly = df.groupby(df["Data_Abertura"].dt.to_period("M")).size()
    monthly.tail(12).plot(kind="line", marker="o", ax=axes[0, 2], title="Aberturas por mês")

    regional = df.groupby("Região")["Valor_Pago_R$"].sum()
    regional = regional.reindex([r for r in REGION_ORDER if r in regional.index] +
                                [r for r in regional.index if r not in REGION_ORDER])
    regional.plot(kind="barh", ax=axes[1, 0], title="Valor pago por macrorregião (R$)")

    if "Seguradora" in df.columns:
        df.groupby("Seguradora").size().sort_values().plot(
            kind="barh", ax=axes[1, 1], title="Sinistros por seguradora"
        )
    else:
        axes[1, 1].axis("off")
        axes[1, 1].set_title("Seguradora (coluna opcional)")
    df["SLA_Status"].value_counts().plot(kind="bar", ax=axes[1, 2], title="Situação do SLA")
    plt.tight_layout()
    path = os.path.join(output_dir, "graficos_sinistros.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path

def export_excel(df, kpis, output):
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Base_Sinistros")
        pd.DataFrame(kpis.items(), columns=["Indicador", "Valor"]).to_excel(
            writer, index=False, sheet_name="Indicadores"
        )
        df["Status"].value_counts().rename_axis("Status").reset_index(
            name="Quantidade"
        ).to_excel(writer, index=False, sheet_name="Resumo_Status")
        df["Tipo_Sinistro"].value_counts().rename_axis("Tipo").reset_index(
            name="Quantidade"
        ).to_excel(writer, index=False, sheet_name="Resumo_Tipos")
        regional = df.groupby("Região")["Valor_Pago_R$"].sum().reindex(
            [r for r in REGION_ORDER if r in df["Região"].unique()] +
            [r for r in df["Região"].unique() if r not in REGION_ORDER]
        ).reset_index()
        regional.to_excel(writer, index=False, sheet_name="Resumo_Regiao")
        if "Seguradora" in df.columns:
            df.groupby("Seguradora").agg(
                Quantidade=("ID_Sinistro", "count"),
                Valor_Pago_R=("Valor_Pago_R$", "sum")
            ).reset_index().to_excel(writer, index=False, sheet_name="Resumo_Seguradora")
    wb = load_workbook(output)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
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
        print(f"- {name}: {value:,.2f}" if isinstance(value, float) else f"- {name}: {value}")
    print(f"Excel gerado: {args.saida}")
    print(f"Gráficos: {image}")

if __name__ == "__main__":
    main()
