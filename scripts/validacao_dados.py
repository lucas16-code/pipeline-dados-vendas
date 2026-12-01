
from pathlib import Path
import pandas as pd


# 1. LOCALIZAÇÃO DOS ARQUIVOS

projeto = Path(__file__).resolve().parent.parent
pasta = projeto / "dados_originais"

arquivos = sorted(
    arquivo
    for arquivo in pasta.rglob("*.xlsx")
    if not arquivo.name.startswith("~$")
)

if not arquivos:
    raise ValueError("Nenhum arquivo Excel encontrado.")


# 2. CONFIGURAÇÕES DA VALIDAÇÃO

categorias_esperadas = [
    "Batata",
    "Bebidas",
    "Biscoito",
    "Chocolates",
    "Combo",
    "Doces",
    "Itens p Combo",
    "MatDeUso",
    "Mercadinho",
    "Paes e Bolos",
    "Sem Categoria"
]

arquivos_esperados = {
    2025: 3,
    2026: 2
}

periodos = {
    2025: ("2025-01-01", "2026-01-01"),
    2026: ("2026-01-01", "2026-11-01")
}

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

colunas_numericas = [
    "tot_qtdItens",
    "tot_qCom",
    "tot_qtdItensCancelados",
    "tot_vNF",
    "rel_indStatusMov"
]

bases = []
problemas = []
inventario = []


# 3. LEITURA E VALIDAÇÃO DOS ARQUIVOS

print("\n--- VALIDAÇÃO DOS ARQUIVOS ---")

for arquivo in arquivos:

    categoria = arquivo.parent.name
    caminho = str(arquivo.relative_to(pasta))

    try:
        ano = int(arquivo.parent.parent.name)

        if ano not in periodos:
            problemas.append(f"{caminho}: ano inesperado.")
            continue

        inventario.append({
            "Ano": ano,
            "Categoria": categoria,
            "Arquivo": caminho
        })

        df = pd.read_excel(
            arquivo,
            dtype={"rel_idMov": "string"}
        )

    except Exception as erro:
        problemas.append(f"{caminho}: {erro}")
        continue

    faltantes = [
        coluna for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if faltantes:
        problemas.append(
            f"{caminho}: colunas ausentes: {faltantes}"
        )
        continue

    df = df[colunas_necessarias].copy()

    df["ano_origem"] = ano
    df["categoria_origem"] = categoria
    df["arquivo_origem"] = caminho

    if categoria not in categorias_esperadas:
        problemas.append(f"{caminho}: categoria inesperada.")

    print(
        f"Ano: {ano} | "
        f"Categoria: {categoria} | "
        f"Arquivo: {arquivo.name} | "
        f"Registros: {len(df)}"
    )

    # Validação das datas

    df["rel_dhEmi"] = pd.to_datetime(
        df["rel_dhEmi"],
        errors="coerce"
    )

    datas_invalidas = df["rel_dhEmi"].isna().sum()

    if datas_invalidas:
        problemas.append(
            f"{caminho}: {datas_invalidas} datas inválidas."
        )

    inicio, fim = periodos[ano]

    fora_periodo = (
        df["rel_dhEmi"].notna() &
        ~df["rel_dhEmi"].between(
            pd.Timestamp(inicio),
            pd.Timestamp(fim),
            inclusive="left"
        )
    ).sum()

    if fora_periodo:
        problemas.append(
            f"{caminho}: {fora_periodo} datas fora do período."
        )

    # Validação numérica

    for coluna in colunas_numericas:

        original = df[coluna].copy()

        convertido = pd.to_numeric(
            original,
            errors="coerce"
        )

        invalidos = (
            original.notna() & convertido.isna()
        ).sum()

        if invalidos:
            problemas.append(
                f"{caminho}: {coluna} possui "
                f"{invalidos} valores não numéricos."
            )

        df[coluna] = convertido

    # Validação dos IDs

    df["rel_idMov"] = (
        df["rel_idMov"]
        .str.strip()
        .replace("", pd.NA)
    )

    ids_ausentes = df["rel_idMov"].isna().sum()

    if ids_ausentes:
        problemas.append(
            f"{caminho}: {ids_ausentes} IDs ausentes."
        )

    valores_ausentes = df["tot_vNF"].isna().sum()

    if valores_ausentes:
        problemas.append(
            f"{caminho}: {valores_ausentes} valores ausentes."
        )

    bases.append(df)


# 4. CONFERÊNCIA DA QUANTIDADE DE ARQUIVOS

print("\n--- CONFERÊNCIA DOS ARQUIVOS ---")

df_inventario = pd.DataFrame(
    inventario,
    columns=["Ano", "Categoria", "Arquivo"]
)

for ano, quantidade in arquivos_esperados.items():

    for categoria in categorias_esperadas:

        encontrados = len(
            df_inventario[
                (df_inventario["Ano"] == ano) &
                (df_inventario["Categoria"] == categoria)
            ]
        )

        if encontrados != quantidade:
            problemas.append(
                f"{ano} | {categoria}: "
                f"esperados {quantidade} arquivos, "
                f"encontrados {encontrados}."
            )

total_esperado = (
    sum(arquivos_esperados.values())
    * len(categorias_esperadas)
)

print(f"Total esperado: {total_esperado} arquivos")
print(f"Total encontrado: {len(arquivos)}")
print(f"Total importado: {len(bases)}")

if not bases:
    raise ValueError("Nenhuma base válida para consolidação.")


# 5. CONSOLIDAÇÃO TEMPORÁRIA

dados = pd.concat(bases, ignore_index=True)

print("\n--- REGISTROS POR ANO ---")
print(dados.groupby("ano_origem").size())

print("\n--- REGISTROS POR ANO E CATEGORIA ---")
print(
    dados.groupby(
        ["categoria_origem", "ano_origem"]
    ).size().unstack(fill_value=0)
)


# 6. QUALIDADE DAS DATAS

print("\n--- PERÍODOS ENCONTRADOS ---")

print(
    dados.groupby("ano_origem")["rel_dhEmi"]
    .agg(["min", "max"])
)

print("\n--- REGISTROS POR MÊS ---")

dados["mes"] = dados["rel_dhEmi"].dt.to_period("M")

print(dados.groupby("mes").size())


# 7. VALORES AUSENTES

print("\n--- VALORES AUSENTES POR ANO ---")

print(
    dados.groupby("ano_origem")[colunas_necessarias]
    .agg(lambda coluna: coluna.isna().sum())
    .T
)


# 8. VERIFICAÇÃO DOS IDs

print("\n--- MOVIMENTAÇÕES ÚNICAS POR ANO ---")

print(
    dados.groupby("ano_origem")["rel_idMov"]
    .nunique()
)

ids_2025 = set(
    dados.loc[
        dados["ano_origem"] == 2025,
        "rel_idMov"
    ].dropna()
)

ids_2026 = set(
    dados.loc[
        dados["ano_origem"] == 2026,
        "rel_idMov"
    ].dropna()
)

ids_compartilhados = ids_2025.intersection(ids_2026)

print(
    "\nIDs presentes em ambos os anos:",
    len(ids_compartilhados)
)


# 9. VERIFICAÇÃO DE DUPLICIDADES

print("\n--- DUPLICIDADES ---")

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
    subset=[
        "ano_origem",
        "rel_idMov",
        "categoria_origem"
    ],
    keep=False
)

print(
    "Registros com ID repetido na mesma categoria e ano:",
    repeticoes_categoria.sum()
)


# 10. TIPOS DE MOVIMENTAÇÃO E STATUS

print("\n--- MOVIMENTAÇÕES POR ANO ---")

print(
    dados.groupby(
        [
            "ano_origem",
            "mov_descTp",
            "rel_indStatusMov"
        ],
        dropna=False
    )["tot_vNF"].agg(["count", "sum"])
)

status_inesperados = (
    ~dados["rel_indStatusMov"].isin([2, 3])
).sum()

if status_inesperados:
    problemas.append(
        f"Encontrados {status_inesperados} registros "
        "com status diferente de 2 ou 3."
    )


# 11. VALIDAÇÃO DO FATURAMENTO

print("\n--- TOTAL BRUTO POR ANO ---")

print(
    dados.groupby("ano_origem")["tot_vNF"]
    .sum().round(2)
)

vendas_validas = dados[
    dados["mov_descTp"].isin(
        ["Nota Fiscal 65", "Orçamento"]
    ) &
    (dados["rel_indStatusMov"] == 2)
]

print("\n--- FATURAMENTO EFETIVADO POR ANO ---")

print(
    vendas_validas.groupby("ano_origem")["tot_vNF"]
    .sum().round(2)
)

print("\n--- FATURAMENTO EFETIVADO POR MÊS ---")

print(
    vendas_validas.groupby("mes")["tot_vNF"]
    .sum().round(2)
)

print("\n--- VALORES NEGATIVOS ---")

print(
    dados[dados["tot_vNF"] < 0]
    .groupby("ano_origem")["tot_vNF"]
    .agg(["count", "sum"])
)


# 12. RELATÓRIO FINAL

print("\n--- RELATÓRIO FINAL DE VALIDAÇÃO ---")

print(f"Total de registros: {len(dados):,}")
print(f"Total de arquivos importados: {len(bases)}")
print(f"Problemas identificados: {len(problemas)}")

if problemas:

    for problema in problemas:
        print(f"ALERTA: {problema}")

else:
    print("Nenhum problema estrutural identificado.")

print("\nNenhum arquivo original foi modificado.")
print("Nenhum arquivo tratado foi sobrescrito.")

print("\n--- ANÁLISE DOS PAGAMENTOS AUSENTES ---")

sem_pagamento = dados[dados["mov_descPag"].isna()]

print(
    sem_pagamento.groupby(
        [
            "ano_origem",
            "mov_descTp",
            "rel_indStatusMov"
        ]
    )["tot_vNF"].agg(["count", "sum"])
)