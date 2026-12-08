import pandas as pd
from sqlalchemy import create_engine
import pyarrow
import psycopg2

# Ler o parquet
df = pd.read_parquet('./data/silver/despesas/')

# Conecta no postgres
engine = create_engine('postgresql+psycopg2://admin:admin@localhost:5432/camara')

# Salvar na tabela 'silver_despesas' (o 'replace' recria a tabela toda vez)
df.to_sql('silver_despesas', engine, if_exists='replace', index=False)

