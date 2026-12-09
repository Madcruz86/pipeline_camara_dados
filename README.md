# Pipeline de Dados Abertos da Câmara dos Deputados

Pipeline de Engenharia de Dados end-to-end que extrai, transforma e modela dados públicos de despesas (CEAP) e deputados da Câmara Federal.

## Stack
- **Ingestão:** Python + AWS S3 (Pandas, Boto3), SQL
- **Transformação:** PySpark (camada Silver)
- **Armazenamento:** AWS S3 (Data Lake), PostgreSQL (Data Warehouse local via Docker)
- **Modelagem:** dbt + PostgreSQL (camada Gold)
- **Orquestração:** Apache Airflow *(em desenvolvimento)*
- **Qualidade de Dados:** Testes dbt

## Arquitetura
![Arquitetura do Pipeline na AWS](docs/arquitetura.png)
O fluxo de dados foi construído em camada (Medallion Architecture):

1. **Ingestão (RAW/Bronze):** Script em Python consome API da Câmara de deputados, lida com paginação e salva os dados brutos em JSON no Amazon S3.
2. **Tratamento (Silver):** Job em Pyspark lê os dados brutos, aplica tipagem (Decimal, Date), remove duplicatas e salva em formato Parquet (otimizado para leitura).
3. **Modelagem (Gold):** Utilização do dbt para criar modelos dimenssionais (Star schema) no PostgreSQL, transformando os dados em tabelas de Fato e dimensão prontas para consumo analítico.

## Como executar
1. Clone o repositório.
2. Crie um ambiente virtual e instale as dependências:
                        `pip install -r requirements.txt`

3. Configure suas credenciais AWS (
                                    `aws configure`
).
4. Execute a ingestão:
                        `python ingestion/extract.py`

5. Execute a transformação Silver:
                        `python spark/transform_silver.py`

6. Suba o banco Postgres via Docker:
`docker run --name postges-dbt -e POSTGRES_USER=seu_usuário -e POSTGRES_PASSWORD=sua_senha -e POSTGRES_DB=camara -p 5432:5432 -d postgres`

7. Carregue os dados no Postgres:
                          `phyton spark/load_postgres.py`

8. Rode os modelos dbt:
                            `dbt run` (dentro da pasta do projeto dbt).

9. Rode os testes de qualidade:
                                `dbt test`

## Qualidade de Dados (Data Quality)
Durante a modelagem no dbt, foram implementados testes automatizados (
                                    `unique`
e
                                    `not_null`
).
**Case de destaque:** O teste de 
                                    `not_null`
 na coluna de data da tabela Fato identificou 11 registros com datas inválidas na origem, que foram tratados e filtrados antes de chegar à camada de consumo. Isso garante que os relatórios não tenham distorções temporais.

 ## Decisões Técnicas
- **Por que PySpark?** Para silular um ambiente de processamento distribuído, essencial para volumes de dados que não cabem na mémoria RAM.
- **Por que Parquet na camada Silver?** Por ser um formato colunar comprimido, que reduz custos de armazenamento e acelera consultas no Spark e no dbt.
- **Porque dbt na camada Gold?** Para aplicar engenharia de software ao SQL (versionamento, testes e documentação).

