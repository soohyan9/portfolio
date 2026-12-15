from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("bike_stations_202512_parquet").getOrCreate()

in_path = "s3://team5-big-data/l0/bike_stations/stations_202512.csv"
out_path = "s3://team5-big-data/l0/bike_stations/parquet"

print("[START] stations_202512.csv 처리 중...")
df = (
    spark.read.option("header", "true")
    .option("quote", '"')
    .option("escape", '"')
    .option("multiLine", "false")
    .option("encoding", "UTF-8")
    .csv(in_path)
)

# 용량이 작으므로 파일이 너무 잘게 쪼개지지 않게 coalesce(1)로 합쳐 저장하는 것도 깔끔함
(
    df.coalesce(1)
    .write.mode("overwrite")
    .option("compression", "snappy")
    .parquet(out_path)
)

print(f"[DONE] 완료 -> {out_path}")