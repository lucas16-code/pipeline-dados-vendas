
from pathlib import Path
import pandas as pd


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

inicio = pd.Timestamp("2026-01-01")
fim = pd.Timestamp("2026-11-01")

fora_periodo = ~dados["rel_dhEmi"].between(
    inicio,
    fim,
    inclusive="left"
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
    saida / "vendas_consolidadas_2026.xlsx"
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
