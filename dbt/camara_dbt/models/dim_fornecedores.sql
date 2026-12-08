{{ config(materialized='table') }}

SELECT
    ROW_NUMBER() OVER (ORDER BY nome_fornecedor) AS sk_fornecedor,
    nome_fornecedor
FROM {{ ref('stg_despesas')}}
GROUP BY nome_fornecedor