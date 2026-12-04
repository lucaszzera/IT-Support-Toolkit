"""Dashboard operacional de sinistros com dados demonstrativos.
Uso: python dashboard_sinistros.py --entrada Base_Sinistros_2000.csv
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

REGIONS = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
TYPES = ["Colisão", "Colisão 3ª", "Furto", "Roubo", "Enchente", "Roubo/Furto recuperado"]
STATUSES = ["Concluído", "Em análise", "Aguardando documentos", "Aguardando oficina", "Negado"]
UF_REGION = {
    "AC":"Norte","AP":"Norte","AM":"Norte","PA":"Norte","RO":"Norte","RR":"Norte","TO":"Norte",
    "AL":"Nordeste","BA":"Nordeste","CE":"Nordeste","MA":"Nordeste","PB":"Nordeste","PE":"Nordeste","PI":"Nordeste","RN":"Nordeste","SE":"Nordeste",
    "DF":"Centro-Oeste","GO":"Centro-Oeste","MT":"Centro-Oeste","MS":"Centro-Oeste",
    "ES":"Sudeste","MG":"Sudeste","RJ":"Sudeste","SP":"Sudeste","PR":"Sul","RS":"Sul","SC":"Sul"
}

def load_data(path):
    path = Path(path)
    df = pd.read_csv(path, encoding="utf-8-sig") if path.suffix.lower()==".csv" else pd.read_excel(path, sheet_name="Base_Sinistros")
    required = ["ID_Sinistro","Data_Abertura","Status","Tipo_Sinistro","UF","Região","Dias_Em_Aberto","Prazo_SLA_Dias"]
    missing = [c for c in required if c not in df.columns]
    if missing: raise ValueError(f"Colunas ausentes: {missing}")
    df["Data_Abertura"] = pd.to_datetime(df["Data_Abertura"], errors="coerce")
    df["UF"] = df["UF"].astype(str).str.upper().str.strip()
    df["Região"] = df["UF"].map(UF_REGION).fillna(df["Região"].astype(str).str.strip())
    for c in ["Dias_Em_Aberto","Prazo_SLA_Dias"]: df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    df["SLA_Status"] = (df["Dias_Em_Aberto"] > df["Prazo_SLA_Dias"]).map({True:"Acima do prazo",False:"Dentro do prazo"})
    return df

def build_dashboard(df, output):
    output = Path(output); output.parent.mkdir(parents=True, exist_ok=True)
    total=len(df); concluded=int((df.Status=="Concluído").sum()); denied=int((df.Status=="Negado").sum())
    ongoing=total-concluded-denied
    type_counts=df.Tipo_Sinistro.value_counts().reindex(TYPES,fill_value=0)
    region_counts=df["Região"].value_counts().reindex(REGIONS,fill_value=0)
    cross=pd.crosstab(df["Região"],df.Tipo_Sinistro).reindex(index=REGIONS,columns=TYPES,fill_value=0)
    monthly=df.groupby(df.Data_Abertura.dt.to_period("M")).size().sort_index()
    status_counts=df.Status.value_counts().reindex(STATUSES,fill_value=0)
    top_ufs=df.UF.value_counts().head(10).sort_values()
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.titlesize":11,"axes.labelsize":8})
    fig=plt.figure(figsize=(18,12),facecolor="#f3f6fb")
    gs=GridSpec(3,4,figure=fig,left=.045,right=.98,top=.78,bottom=.07,wspace=.35,hspace=.48)
    fig.text(.05,.95,"DASHBOARD DE CONTROLE DE SINISTROS",fontsize=22,fontweight="bold",color="#14233b")
    d0,d1=df.Data_Abertura.min(),df.Data_Abertura.max()
    period=f"{d0:%m/%Y}–{d1:%m/%Y}" if pd.notna(d0) and pd.notna(d1) else "Período não informado"
    fig.text(.05,.915,f"Painel operacional • {total:,} registros fictícios • {period}".replace(",","."),fontsize=10,color="#64748b")
    kpis=[("SINISTROS REGISTRADOS",f"{total:,}".replace(",",".")),("CONCLUÍDOS",f"{concluded:,}".replace(",",".")),("EM ANDAMENTO",f"{ongoing:,}".replace(",",".")),("UFs REPRESENTADAS",str(df.UF.nunique()))]
    for i,(label,value) in enumerate(kpis):
        ax=fig.add_axes([.05+i*.235,.815,.215,.075]); ax.set_facecolor("white")
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_xticks([]); ax.set_yticks([])
        ax.text(.06,.68,label,transform=ax.transAxes,color="#64748b",fontsize=8,fontweight="bold")
        ax.text(.06,.18,value,transform=ax.transAxes,color="#14233b",fontsize=21,fontweight="bold")
    axes=[fig.add_subplot(gs[0,0:2]),fig.add_subplot(gs[0,2:4]),fig.add_subplot(gs[1,0:2]),fig.add_subplot(gs[1,2:4]),fig.add_subplot(gs[2,0:2]),fig.add_subplot(gs[2,2:4])]
    a1,a2,a3,a4,a5,a6=axes
    for ax in axes:
        ax.set_facecolor("white")
        for s in ax.spines.values(): s.set_color("#e2e8f0")
    type_counts.sort_values().plot.barh(ax=a1,color="#356ac3")
    a1.set_title("Sinistros por tipo",loc="left",fontweight="bold",pad=12); a1.set_xlabel("Quantidade"); a1.set_ylabel(""); a1.grid(axis="x",alpha=.2); a1.set_axisbelow(True)
    for p in a1.patches: a1.text(p.get_width()+5,p.get_y()+p.get_height()/2,str(int(p.get_width())),va="center",fontsize=8)
    region_counts.plot.bar(ax=a2,color="#1e9a8a")
    a2.set_title("Sinistros por macrorregião",loc="left",fontweight="bold",pad=12); a2.set_ylabel("Quantidade"); a2.set_xlabel(""); a2.tick_params(axis="x",rotation=0); a2.grid(axis="y",alpha=.2); a2.set_axisbelow(True)
    for p in a2.patches: a2.text(p.get_x()+p.get_width()/2,p.get_height()+8,str(int(p.get_height())),ha="center",fontsize=8)
    monthly.index=monthly.index.astype(str); monthly.plot(ax=a3,marker="o",linewidth=2,color="#6d5bd0")
    a3.set_title("Evolução mensal de aberturas",loc="left",fontweight="bold",pad=12); a3.set_ylabel("Sinistros"); a3.set_xlabel(""); a3.tick_params(axis="x",rotation=45,labelsize=7); a3.grid(alpha=.2)
    a4.imshow(cross.values,aspect="auto",cmap="Blues")
    a4.set_title("Tipos de sinistro por região",loc="left",fontweight="bold",pad=12)
    a4.set_xticks(range(len(TYPES))); a4.set_xticklabels(["Colisão","Colisão 3ª","Furto","Roubo","Enchente","Recuperado"],rotation=25,ha="right",fontsize=7)
    a4.set_yticks(range(len(REGIONS))); a4.set_yticklabels(REGIONS)
    for i in range(len(REGIONS)):
        for j in range(len(TYPES)): a4.text(j,i,str(int(cross.iloc[i,j])),ha="center",va="center",fontsize=7,color="#10243e")
    status_counts.sort_values().plot.barh(ax=a5,color="#e39b45")
    a5.set_title("Distribuição por status",loc="left",fontweight="bold",pad=12); a5.set_xlabel("Quantidade"); a5.set_ylabel(""); a5.grid(axis="x",alpha=.2); a5.set_axisbelow(True)
    for p in a5.patches: a5.text(p.get_width()+3,p.get_y()+p.get_height()/2,str(int(p.get_width())),va="center",fontsize=8)
    top_ufs.plot.barh(ax=a6,color="#4787a8")
    a6.set_title("Top 10 UFs por quantidade de sinistros",loc="left",fontweight="bold",pad=12); a6.set_xlabel("Quantidade"); a6.set_ylabel(""); a6.grid(axis="x",alpha=.2); a6.set_axisbelow(True)
    for p in a6.patches: a6.text(p.get_width()+2,p.get_y()+p.get_height()/2,str(int(p.get_width())),va="center",fontsize=8)
    fig.text(.05,.025,"Base sintética para portfólio. Indicadores calculados diretamente dos registros; não representa dados reais de seguradoras.",fontsize=8,color="#64748b")
    fig.savefig(output,dpi=180,bbox_inches="tight",facecolor=fig.get_facecolor()); plt.close(fig)
    return output

def export_excel(df, output):
    with pd.ExcelWriter(output,engine="openpyxl") as w:
        df.to_excel(w,index=False,sheet_name="Base_Sinistros")
        df.Tipo_Sinistro.value_counts().rename_axis("Tipo").reset_index(name="Quantidade").to_excel(w,index=False,sheet_name="Resumo_Tipos")
        df["Região"].value_counts().reindex(REGIONS,fill_value=0).rename_axis("Região").reset_index(name="Quantidade").to_excel(w,index=False,sheet_name="Resumo_Regiao")
        pd.crosstab(df["Região"],df.Tipo_Sinistro).reindex(index=REGIONS,columns=TYPES,fill_value=0).to_excel(w,sheet_name="Tipo_por_Regiao")
        df.Status.value_counts().rename_axis("Status").reset_index(name="Quantidade").to_excel(w,index=False,sheet_name="Resumo_Status")

def main():
    p=argparse.ArgumentParser(description="Dashboard demonstrativo de sinistros")
    p.add_argument("--entrada",default="Base_Sinistros_2000.csv")
    p.add_argument("--saida",default="dashboard-sinistros.png")
    p.add_argument("--excel",default="Resumo_Sinistros.xlsx")
    a=p.parse_args(); df=load_data(a.entrada)
    print(f"Sinistros: {len(df):,}".replace(",",".")); print("Dashboard:",build_dashboard(df,a.saida))
    export_excel(df,a.excel); print("Excel:",a.excel)

if __name__=="__main__": main()
