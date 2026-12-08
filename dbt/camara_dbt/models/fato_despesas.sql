{{ config(materialize='table') }}

SELECT
    d.data_despesa,
    f.sk_fornecedor,
    d.valor_liquido,
    d.tipo_despesa
FROM {{ ref('stg_despesas') }} d
LEFT JOIN {{ ref('dim_fornecedores') }} f
    ON d.nome_fornecedor = f.nome_fornecedor
WHERE d.data_despesa IS NOT NULL