
from pathlib import Path
import pandas as pd
import unicodedata


# 1. LOCALIZAÇÃO DOS ARQUIVOS

projeto = Path(__file__).resolve().parent.parent
pasta = projeto / "dados_originais"
saida = projeto / "dados_tratados"

saida.mkdir(parents=True, exist_ok=True)

arquivos = sorted(
    arquivo
    for arquivo in pasta.rglob("*.xlsx")
    if not arquivo.name.startswith("~$")
)

if not arquivos:
    raise ValueError("Nenhum arquivo Excel encontrado.")

print("\n--- ARQUIVOS ENCONTRADOS ---")

for arquivo in arquivos:
    print(
        f"Categoria: {arquivo.parent.name} | "
        f"Arquivo: {arquivo.name}"
    )

print(f"\nTotal de arquivos: {len(arquivos)}")


# 2. LEITURA E CONSOLIDAÇÃO

bases = []

colunas_necessarias = [
    "rel_dhEmi",
    "tot_qtdItens",
    "tot_qCom",
    "tot_qtdItensCancelados",
    "tot_vNF",
    "mov_descPag",
    "mov_descTp",
    "rel_indStatusMov",
    "rel_idMov"
]

for arquivo in arquivos:

    df = pd.read_excel(
        arquivo,
        dtype={"rel_idMov": "string"}
    )

    faltantes = [
        coluna for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if faltantes:
        raise ValueError(
            f"Arquivo {arquivo.name}: "
            f"colunas ausentes: {faltantes}"
        )

    df = df[colunas_necessarias].copy()

    df["ano_origem"] = int(arquivo.parent.parent.name)
    df["categoria_origem"] = arquivo.parent.name
    df["arquivo_origem"] = arquivo.name
    

    bases.append(df)

dados = pd.concat(bases, ignore_index=True)

print("\n--- CONSOLIDAÇÃO ---")
print(f"Arquivos importados: {len(arquivos)}")
print(f"Total de registros: {len(dados)}")
print(f"Total de colunas: {len(dados.columns)}")

print("\nRegistros por categoria:")
print(dados.groupby("categoria_origem").size())


# 3. TRATAMENTO E VALIDAÇÃO DAS DATAS

dados["rel_dhEmi"] = pd.to_datetime(
    dados["rel_dhEmi"],
    errors="coerce"
)

datas_invalidas = dados["rel_dhEmi"].isna().sum()

if datas_invalidas:
    raise ValueError(
        f"Encontradas {datas_invalidas} datas inválidas."
    )

fora_periodo = (
    dados["rel_dhEmi"].dt.year != dados["ano_origem"]
)

if fora_periodo.any():
    raise ValueError(
        f"Encontrados {fora_periodo.sum()} "
        "registros fora do período."
    )

print("\n--- VALIDAÇÃO DAS DATAS ---")
print(f"Datas inválidas: {datas_invalidas}")
print(f"Registros fora do período: {fora_periodo.sum()}")
print(f"Primeira data: {dados['rel_dhEmi'].min()}")
print(f"Última data: {dados['rel_dhEmi'].max()}")


# 4. VALIDAÇÃO DOS VALORES NUMÉRICOS

colunas_numericas = [
    "tot_qtdItens",
    "tot_qCom",
    "tot_qtdItensCancelados",
    "tot_vNF"
]

for coluna in colunas_numericas:

    original = dados[coluna].copy()

    convertido = pd.to_numeric(
        original,
        errors="coerce"
    )

    invalidos = (
        original.notna() & convertido.isna()
    ).sum()

    if invalidos:
        raise ValueError(
            f"Coluna {coluna}: "
            f"{invalidos} valores não numéricos."
        )

    dados[coluna] = convertido

if dados["tot_vNF"].isna().any():
    raise ValueError(
        "Existem valores ausentes em tot_vNF."
    )

print("\n--- VALIDAÇÃO NUMÉRICA ---")
print(dados[colunas_numericas].dtypes)

print("\nValores ausentes:")
print(dados[colunas_numericas].isna().sum())


# 5. VERIFICAÇÃO DE DUPLICAÇÕES

print("\n--- VERIFICAÇÃO DE DUPLICAÇÕES ---")

colunas_comparacao = [
    coluna for coluna in dados.columns
    if coluna != "arquivo_origem"
]

duplicados = dados.duplicated(
    subset=colunas_comparacao,
    keep=False
)

print(
    "Registros envolvidos em duplicações exatas:",
    duplicados.sum()
)

repeticoes_categoria = dados.duplicated(
    subset=["rel_idMov", "categoria_origem"],
    keep=False
)

print(
    "Registros com ID repetido na mesma categoria:",
    repeticoes_categoria.sum()
)

print(
    "Movimentações únicas:",
    dados["rel_idMov"].nunique()
)

if dados["rel_idMov"].isna().any():
    raise ValueError(
        "Existem IDs de movimentação ausentes."
    )

# Nenhum registro será excluído automaticamente.


# 6. ANÁLISE DOS IDs COMPARTILHADOS

print("\n--- ANÁLISE DOS IDs COMPARTILHADOS ---")

analise_ids = (
    dados.groupby("rel_idMov")
    .agg(
        categorias=("categoria_origem", "nunique"),
        arquivos=("arquivo_origem", "nunique"),
        valores_diferentes=("tot_vNF", "nunique"),
        registros=("rel_idMov", "size")
    )
)

print(
    "IDs em mais de uma categoria:",
    (analise_ids["categorias"] > 1).sum()
)

print(
    "IDs em mais de um arquivo:",
    (analise_ids["arquivos"] > 1).sum()
)

print(
    "IDs com valores diferentes:",
    (analise_ids["valores_diferentes"] > 1).sum()
)


# 7. TIPOS DE MOVIMENTAÇÃO

print("\n--- TIPOS DE MOVIMENTAÇÃO ---")

movimentacoes = (
    dados.groupby(
        ["mov_descTp", "rel_indStatusMov"],
        dropna=False
    )["tot_vNF"]
    .agg(["count", "sum"])
)

print(movimentacoes)

total_geral = dados["tot_vNF"].sum()

print("\n--- TOTAL GERAL DO RELATÓRIO ---")
print(f"R$ {total_geral:,.2f}")


# 8. RENOMEAÇÃO DAS COLUNAS

dados = dados.rename(columns={
    "ano_origem": "Ano",
    "categoria_origem": "Categoria",
    "arquivo_origem": "Arquivo de Origem",
    "rel_dhEmi": "Data e Hora",
    "tot_qtdItens": "Itens Registrados",
    "tot_qCom": "Quantidade Vendida",
    "tot_qtdItensCancelados": "Itens Cancelados",
    "tot_vNF": "Valor Total",
    "mov_descPag": "Forma de Pagamento",
    "mov_descTp": "Tipo de Movimentação",
    "rel_indStatusMov": "Status",
    "rel_idMov": "ID da Movimentação"
})


# 9. EXPORTAÇÃO PARA O POWER BI

arquivo_saida = (
    saida / "vendas_consolidadas.xlsx"
)

dados.to_excel(
    arquivo_saida,
    index=False,
    engine="openpyxl"
)

print("\n--- EXPORTAÇÃO CONCLUÍDA ---")
print(f"Arquivo: {arquivo_saida}")
print(f"Registros exportados: {len(dados)}")
print(f"Colunas exportadas: {len(dados.columns)}")

print("\nBase preparada para o Power BI!")

# 10. SIMULAÇÃO DE CENÁRIOS ESTRATÉGICOS

vendas_validas = dados[
    (dados["Tipo de Movimentação"] == "Nota Fiscal 65") &
    (dados["Status"] == 2)
].copy()

vendas_validas["Mes"] = (
    vendas_validas["Data e Hora"]
    .dt.to_period("M")
    .dt.to_timestamp()
)


# --- ESTRATÉGIA A: CROSS-SELLING ---

resumo_cupons = (
    vendas_validas.groupby("ID da Movimentação", as_index=False)
    .agg(
        Total_Itens=("Itens Registrados", "sum"),
        Total_Qtd=("Quantidade Vendida", "sum"),
        Qtd_Categorias=("Categoria", "nunique")
    )
)

ids_item_unico = set(
    resumo_cupons.loc[
        (resumo_cupons["Total_Itens"] == 1) &
        (resumo_cupons["Total_Qtd"] == 1) &
        (resumo_cupons["Qtd_Categorias"] == 1),
        "ID da Movimentação"
    ]
)

cupons_alvo = vendas_validas[
    vendas_validas["ID da Movimentação"].isin(ids_item_unico)
][["Mes", "ID da Movimentação"]].drop_duplicates()

taxa_conversao = 0.15
valor_item_cross_sell = 2.00

simulacao_cs = (
    cupons_alvo.groupby("Mes")["ID da Movimentação"]
    .count()
    .rename("Cupons_Item_Unico")
    .reset_index()
)

faturamento_real_mes = (
    vendas_validas.groupby("Mes")["Valor Total"]
    .sum()
    .rename("Faturamento_Real")
    .reset_index()
)

df_cross_sell = faturamento_real_mes.merge(
    simulacao_cs,
    on="Mes",
    how="left"
)

df_cross_sell["Cupons_Item_Unico"] = (
    df_cross_sell["Cupons_Item_Unico"]
    .fillna(0)
    .astype(int)
)

df_cross_sell["Valor_Item_Ofertado"] = valor_item_cross_sell
df_cross_sell["Taxa_Conversao"] = taxa_conversao

df_cross_sell["Cupons_Convertidos"] = (
    df_cross_sell["Cupons_Item_Unico"] * taxa_conversao
).round().astype(int)

df_cross_sell["Ganho_Incremental_CrossSell"] = (
    df_cross_sell["Cupons_Convertidos"] *
    valor_item_cross_sell
).round(2)

# --- ESTRATÉGIA B: RENEGOCIAÇÃO DE TAXAS (MDR) ---

def classificar_pagamento(pag):

    if pd.isna(pag):
        return "Outros"

    pag = str(pag).strip().upper()
    pag = unicodedata.normalize("NFKD", pag)
    pag = "".join(
        caractere for caractere in pag
        if not unicodedata.combining(caractere)
    )

    if "|" in pag:
        return "Pagamento Misto"

    if "CREDITO" in pag:
        return "Cartão de Crédito"

    if "DEBITO" in pag:
        return "Cartão de Débito"

    if "VOUCHER" in pag:
        return "Voucher (VA/VR)"

    if "PIX" in pag:
        return "Pix"

    if "DINHEIRO" in pag:
        return "Dinheiro"

    return "Outros"


vendas_validas["Modalidade_Pagamento"] = (
    vendas_validas["Forma de Pagamento"]
    .apply(classificar_pagamento)
)

# Taxas hipotéticas utilizadas para simulação de cenários.
# Não representam taxas contratuais reais da empresa.
taxas_referencia = {
    "Cartão de Crédito": (0.0320, 0.0250),
    "Voucher (VA/VR)":   (0.0650, 0.0550),
    "Cartão de Débito":  (0.0150, 0.0120),
    "Pix":               (0.0000, 0.0000),
    "Dinheiro":          (0.0000, 0.0000),
    "Pagamento Misto":   (float("nan"), float("nan")),
    "Outros":            (float("nan"), float("nan"))
}

df_taxas = (
    vendas_validas.groupby(
        ["Mes", "Modalidade_Pagamento"],
        as_index=False
    )
    .agg(
        Registros=("Valor Total", "count"),
        Volume_Transacionado=("Valor Total", "sum")
    )
    .sort_values(
        ["Mes", "Volume_Transacionado"],
        ascending=[True, False]
    )
)

df_taxas["Taxa_Atual"] = (
    df_taxas["Modalidade_Pagamento"]
    .map(lambda x: taxas_referencia[x][0])
)

df_taxas["Taxa_Renegociada"] = (
    df_taxas["Modalidade_Pagamento"]
    .map(lambda x: taxas_referencia[x][1])
)

df_taxas["Custo_Taxa_Atual"] = (
    df_taxas["Volume_Transacionado"] *
    df_taxas["Taxa_Atual"]
).round(2)

df_taxas["Custo_Taxa_Renegociada"] = (
    df_taxas["Volume_Transacionado"] *
    df_taxas["Taxa_Renegociada"]
).round(2)

df_taxas["Economia_Estimada_Taxas"] = (
    df_taxas["Custo_Taxa_Atual"] -
    df_taxas["Custo_Taxa_Renegociada"]
).round(2)


# --- EXPORTAÇÃO DAS SIMULAÇÕES ---

arquivo_simulacao = saida / "simulacao_cenarios.xlsx"

with pd.ExcelWriter(arquivo_simulacao, engine="openpyxl") as writer:

    df_cross_sell.to_excel(
        writer,
        sheet_name="Cross_Sell_Mensal",
        index=False
    )

    df_taxas.to_excel(
        writer,
        sheet_name="Taxas_Pagamento",
        index=False
    )

print(f"\nArquivo de simulação gerado: {arquivo_simulacao}")

print(
    df_cross_sell[
        [
            "Mes",
            "Cupons_Item_Unico",
            "Cupons_Convertidos",
            "Ganho_Incremental_CrossSell"
        ]
    ].to_string(index=False)
)


