import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp

spark = (SparkSession.builder.appName("stream_to_bronze")
    .config("spark.sql.extensions",
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    .config("spark.sql.catalog.lake", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.lake.catalog-impl", "org.apache.iceberg.jdbc.JdbcCatalog")
    .config("spark.sql.catalog.lake.uri", "jdbc:postgresql://postgres:5432/iceberg")
    .config("spark.sql.catalog.lake.jdbc.user", "iceberg")
    .config("spark.sql.catalog.lake.jdbc.password", os.environ["POSTGRES_PASSWORD"])
    .config("spark.sql.catalog.lake.warehouse", "hdfs://hadoop-master:9000/project/warehouse")
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate())
spark.sparkContext.setLogLevel("WARN")

spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.bronze")
spark.sql("""
    CREATE TABLE IF NOT EXISTS lake.bronze.events (
        key STRING, value STRING, topic STRING, `partition` INT,
        `offset` BIGINT, kafka_time TIMESTAMP, ingested_at TIMESTAMP
    ) USING iceberg
""")

events = (spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", "kafka:9092")
    .option("subscribe", "healthcare-activity-events")
    .option("startingOffsets", "earliest")
    .load()
    .select(col("key").cast("string"), col("value").cast("string"), col("topic"),
            col("partition"), col("offset"),
            col("timestamp").alias("kafka_time"),
            current_timestamp().alias("ingested_at")))

query = (events.writeStream.format("iceberg").outputMode("append")
    .option("checkpointLocation", "hdfs://hadoop-master:9000/project/checkpoints/events")
    .trigger(availableNow=True)  # read everything waiting, then stop
    .toTable("lake.bronze.events"))
query.awaitTermination()

spark.sql("SELECT COUNT(*) AS total_rows FROM lake.bronze.events").show()
spark.sql("SELECT value FROM lake.bronze.events LIMIT 3").show(truncate=False)
spark.stop()
