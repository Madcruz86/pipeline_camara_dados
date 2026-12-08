{{ config(materialized='view') }}

SELECT
    "dataDocumento" AS data_despesa,
    "nomeFornecedor" AS nome_fornecedor,
    "valorLiquido" AS valor_liquido,
    "tipoDespesa" AS tipo_despesa
FROM public.silver_despesas