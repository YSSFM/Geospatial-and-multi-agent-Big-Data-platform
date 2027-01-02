import os
from sedona.spark import SedonaContext #type:ignore

def session(nom):
    b = SedonaContext.builder().appName(nom)
    for k, v in {
        "spark.sql.extensions": "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
        "spark.sql.catalog.lake": "org.apache.iceberg.spark.SparkCatalog",
        "spark.sql.catalog.lake.catalog-impl": "org.apache.iceberg.jdbc.JdbcCatalog",
        "spark.sql.catalog.lake.uri": "jdbc:postgresql://pg:5432/iceberg",
        "spark.sql.catalog.lake.jdbc.user": "iceberg",
        "spark.sql.catalog.lake.jdbc.password": os.environ["PG_PASSWORD"],
        "spark.sql.catalog.lake.jdbc.schema-version": "V1",
        "spark.sql.catalog.lake.warehouse": "hdfs://hadoop-master:9000/warehouse", }.items():

        b = b.config(k, v)
    s = SedonaContext.create(b.getOrCreate())
    for n in ("bronze", "silver", "gold"):
        s.sql(f"CREATE NAMESPACE IF NOT EXISTS lake.{n}")
    
    return s