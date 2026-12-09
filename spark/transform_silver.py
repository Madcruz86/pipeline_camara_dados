from pyspark.sql import SparkSession
from pyspark.sql.types import DecimalType
from pyspark.sql.functions import col, to_date
import os

spark = (
    SparkSession.builder.appName("transform_silver")
    .master("local[*]")
    .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.262")
    .config("spark.hadoop.fs.s3a.access.key", os.environ["AWS_ACCESS_KEY_ID"])
    .config("spark.hadoop.fs.s3a.secret.key", os.environ["AWS_SECRET_ACCESS_KEY"])
    .config("spark.hadoop.fs.s3a.endpoint", "s3.amazonaws.com")
    .config("spark.hadoop.fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
    .config("spark.hadoop.fs.s3a.connection.timeout", "60000")
    .config("spark.hadoop.fs.s3a.connection.establish.timeout", "60000")
    .config("spark.hadoop.fs.s3a.socket.timeout", "60000")
    .getOrCreate()
)
print(spark.sparkContext._jvm.org.apache.hadoop.util.VersionInfo.getVersion())

try:
    df_bronze = (
        spark.read
        .option("multiLine", True)
        .json('./data/raw/despesas_209787_2024.json')
    )

    df_silver = (
        df_bronze
        .select("dataDocumento", "nomeFornecedor", "valorLiquido", "tipoDespesa")
        .withColumn("valorLiquido", col("valorLiquido").cast(DecimalType(10, 2)))
        .withColumn("dataDocumento", to_date(col("dataDocumento"), "yyyy-MM-dd'T'HH:mm:ss"))
        .dropDuplicates(["dataDocumento", "nomeFornecedor", "valorLiquido"])
    )

    df_silver.printSchema()
    df_teste = df_silver.where(col("dataDocumento").isNull())

    print(f"Contagem de datas nulas: {df_teste.count()}")

    print(f"Total de registros na camada Bronze: {df_bronze.count()}")
    print(f"Total de registros na camada Silver: {df_silver.count()}")

    df_silver.write.mode("overwrite").parquet("s3a://bucket-pipeline-camara-2024/silver/despesas/")
    

finally:
    spark.stop()