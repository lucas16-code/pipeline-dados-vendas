# Pipeline de Dados de Vendas

## 📌 Sobre o projeto

Este projeto consiste no desenvolvimento de um pipeline de dados utilizando Python e Pandas para automatizar a leitura, consolidação, validação e organização de relatórios de vendas exportados de um sistema de gestão comercial.

O objetivo é transformar múltiplos arquivos Excel em uma base de dados estruturada e padronizada, facilitando sua utilização em ferramentas de Business Intelligence, como o Power BI.

## 🎯 Objetivos

- Automatizar a importação de múltiplas planilhas Excel.
- Consolidar os registros em uma única base de dados.
- Validar datas, valores numéricos e campos obrigatórios.
- Identificar possíveis duplicações e movimentações compartilhadas.
- Preservar a rastreabilidade dos registros por arquivo de origem.
- Padronizar os nomes das colunas.
- Exportar os dados tratados para análise no Power BI.

## 🛠️ Tecnologias utilizadas

- **Python:** desenvolvimento do pipeline de processamento.
- **Pandas:** manipulação, consolidação e validação dos dados.
- **OpenPyXL:** leitura e exportação de arquivos Excel.
- **Power BI:** visualização e análise dos dados consolidados.
- **Git e GitHub:** versionamento e documentação do projeto.

## ⚙️ Funcionamento do pipeline

O processamento é dividido em nove etapas:

1. **Localização:** identificação automática dos arquivos Excel nas subpastas de origem.
2. **Consolidação:** importação e união dos dados em um único DataFrame.
3. **Validação de datas:** conversão das datas e verificação do período analisado.
4. **Validação numérica:** identificação de valores incompatíveis com os tipos esperados.
5. **Verificação de duplicações:** identificação de registros repetidos, sem exclusão automática.
6. **Análise de identificadores:** verificação de movimentações compartilhadas entre categorias e arquivos.
7. **Análise de movimentações:** agrupamento por tipo e status, com cálculo de totais.
8. **Padronização:** renomeação das colunas para facilitar a interpretação.
9. **Exportação:** geração de uma planilha consolidada para utilização no Power BI.

## 📁 Estrutura do projeto

```text
pipeline-dados-vendas/
│
├── dados_originais/
│   └── Arquivos Excel de origem (não publicados)
│
├── dados_tratados/
│   └── Arquivos consolidados (não publicados)
│
├── scripts/
│   └── Script Python de processamento
│
├── .gitignore
└── README.md
```

As pastas de dados são utilizadas localmente e não são incluídas no repositório público.

## ▶️ Como executar

**1. Instale as dependências:**

```bash
pip install pandas openpyxl
```

**2. Organize os arquivos:**

Coloque os relatórios Excel na pasta `dados_originais`, mantendo as subpastas de categorias quando necessário.

Os arquivos devem conter as colunas esperadas pelo script.

**3. Execute o script Python:**

```bash
python scripts/nome_do_script.py
```

Substitua `nome_do_script.py` pelo nome real do arquivo.

**4. Consulte o resultado:**

Após o processamento, o arquivo `vendas_consolidadas_2026.xlsx` será gerado na pasta `dados_tratados`.

O script atual está configurado para processar registros de janeiro a outubro de 2026.

## 🔒 Privacidade e segurança

Os dados utilizados no desenvolvimento são provenientes de relatórios comerciais internos.

Por questões de confidencialidade, os arquivos originais e as bases consolidadas não são disponibilizados publicamente.

O repositório tem como finalidade documentar a implementação técnica do pipeline de processamento de dados.

## 📈 Possíveis melhorias

- Parametrização do período de análise.
- Implementação de logs de execução.
- Criação de testes automatizados.
- Suporte à execução periódica.
- Ampliação das análises e visualizações no Power BI.

---

**Projeto desenvolvido com foco em automação, qualidade de dados e Business Intelligence.**