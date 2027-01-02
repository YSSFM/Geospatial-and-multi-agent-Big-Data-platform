from pyspark.sql import functions as F
from commun import session

s = session("stream")
champs = """event_id STRING, event_time STRING, commune_id STRING, facility_id STRING,
 consultations INT, available_beds INT, waiting_time_minutes INT, data_origin STRING"""
s.sql(f"CREATE TABLE IF NOT EXISTS lake.bronze.healthcare_activity ({champs}, ingested_at TIMESTAMP) USING iceberg")
df = (s.readStream.format("kafka").option("kafka.bootstrap.servers", "kafka:9092")
      .option("subscribe", "healthcare-activity-events")
      .option("startingOffsets", "earliest").load()
      .select(F.from_json(F.col("value").cast("string"), champs).alias("m"))
      .select("m.*").withColumn("ingested_at", F.current_timestamp()))
q = (df.writeStream.format("iceberg").outputMode("append")
     .trigger(processingTime="10 seconds")
     .option("checkpointLocation", "hdfs://hadoop-master:9000/project/checkpoints/activity")
     .toTable("lake.bronze.healthcare_activity"))
print("PRET : lancez le producteur", flush=True)
q.awaitTermination(180)   # 3 minutes pour la démonstration
q.stop()
s.sql("""SELECT COUNT(*) messages, percentile_approx(
   unix_micros(ingested_at)/1e6 - unix_micros(to_timestamp(event_time))/1e6, 0.5) latence_mediane_s
  FROM lake.bronze.healthcare_activity""").show()
s.stop()
