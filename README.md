# Pipeline de Dados de Vendas e Inteligência Comercial

## Visão geral

Solução desenvolvida em ambiente empresarial do setor varejista, com o objetivo de automatizar o processamento, a validação e a consolidação de dados comerciais, transformando registros operacionais em informações estratégicas para apoiar a tomada de decisões.

A solução utiliza dados reais de vendas, contemplando o período de janeiro a outubro de 2026, com mais de 369 mil registros distribuídos em 11 categorias de produtos.

O pipeline foi desenvolvido em Python, permitindo a integração dos dados tratados com o Power BI para construção de dashboards, acompanhamento de indicadores comerciais e simulação de cenários estratégicos.

## Objetivos

- Automatizar a consolidação de múltiplos arquivos Excel.
- Reduzir a necessidade de tratamento manual dos dados.
- Garantir a qualidade, a consistência e a rastreabilidade das informações.
- Disponibilizar uma base estruturada para Business Intelligence.
- Identificar oportunidades de crescimento comercial.
- Estimar possibilidades de redução de custos financeiros.
- Apoiar a tomada de decisões baseada em dados.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento e automação do pipeline |
| Pandas | Manipulação, transformação e análise de dados |
| OpenPyXL | Leitura e exportação de arquivos Excel |
| Pathlib | Gerenciamento de arquivos e diretórios |
| Unicodedata | Normalização de informações textuais |
| Power BI | Visualização de dados e indicadores comerciais |
| Git e GitHub | Controle de versão |

## Arquitetura da solução

Sistema de gestão comercial (ERP)
↓
Exportação dos relatórios de vendas
↓
Ingestão dos arquivos Excel
↓
Processamento e validação com Python
↓
Consolidação e transformação dos dados
↓
Simulação de cenários estratégicos
↓
Exportação das bases tratadas
↓
Power BI e inteligência comercial

## Pipeline ETL

### Extração

- Localização automatizada dos arquivos Excel em múltiplos diretórios.
- Identificação das categorias de produtos.
- Validação da estrutura dos arquivos de origem.
- Importação dos registros comerciais.

### Transformação

- Consolidação dos registros em uma única estrutura de dados.
- Padronização de datas e valores numéricos.
- Validação de registros fora do período analisado.
- Identificação de duplicações exatas.
- Análise de identificadores de movimentações compartilhados entre categorias.
- Validação dos tipos e status das movimentações.
- Preservação da origem dos registros para rastreabilidade.
- Padronização dos nomes das colunas.

Identificadores repetidos não são excluídos automaticamente, pois uma mesma compra pode conter produtos de diferentes categorias.

### Carregamento

Exportação dos dados consolidados em formato Excel, disponibilizando uma base estruturada para integração com o Power BI.

## Simulação de cenários estratégicos

Além do processamento dos dados históricos, a solução incorpora simulações comerciais e financeiras para avaliar oportunidades de melhoria nos resultados da operação.

### Estratégia A — Cross-selling

Identificação de compras contendo apenas uma unidade de um único item, permitindo avaliar oportunidades de oferta de produtos complementares.

As movimentações são agrupadas pelo identificador do cupom, evitando que uma compra distribuída entre diferentes categorias seja contabilizada incorretamente.

Parâmetros da simulação:

- Taxa de conversão estimada: 15%.
- Valor do produto adicional: R$ 2,00.
- Análise mensal dos cupons elegíveis.
- Estimativa de conversões.
- Projeção de faturamento incremental.

Os parâmetros podem ser ajustados no código para avaliação de diferentes cenários comerciais.

### Estratégia B — Renegociação de taxas de pagamento (MDR)

Análise do volume financeiro transacionado por modalidade de pagamento, com o objetivo de estimar possíveis economias decorrentes da renegociação das taxas cobradas pelas operadoras.

A estratégia contempla:

- Normalização e classificação das formas de pagamento.
- Identificação das modalidades de crédito, débito, voucher, Pix e dinheiro.
- Consolidação mensal dos valores transacionados.
- Comparação entre taxas de referência e taxas renegociadas.
- Estimativa de economia financeira por modalidade.

Pagamentos mistos e modalidades sem taxas de referência são mantidos na base, mas não recebem estimativas de economia.

As simulações utilizam notas fiscais efetivadas e parâmetros hipotéticos. Os resultados representam estimativas, não ganhos financeiros efetivamente realizados.

## Business Intelligence

Os dados processados são utilizados para construção de dashboards no Power BI, permitindo acompanhar indicadores como:

- Faturamento mensal.
- Desempenho por categoria de produtos.
- Distribuição das formas de pagamento.
- Volume de vendas.
- Cancelamentos.
- Potencial de faturamento incremental.
- Economia estimada com taxas de pagamento.

## Dimensão da base processada

- Mais de 369 mil registros comerciais.
- Mais de 222 mil identificadores únicos de movimentação.
- 11 categorias de produtos.
- 10 meses de histórico comercial.

## Arquivos gerados

**vendas_consolidadas_2026.xlsx**

Base consolidada, validada e estruturada para análise comercial e integração com o Power BI.

**simulacao_cenarios_2026.xlsx**

Arquivo contendo os resultados das simulações estratégicas, distribuídos em duas abas:

- Cross_Sell_Mensal
- Taxas_Pagamento

## Confidencialidade dos dados

Por se tratar de uma solução desenvolvida em ambiente empresarial, os arquivos contendo dados comerciais originais, bases processadas e dashboards internos não são disponibilizados publicamente.

Este repositório apresenta a implementação técnica do pipeline, suas regras de processamento e metodologias de análise, preservando a confidencialidade das informações empresariais.

## Autor

Lucas de Andrade da Fonte

Estagiário de TI | Estudante de Análise e Desenvolvimento de Sistemas

LinkedIn: https://linkedin.com/in/lucasfonte16