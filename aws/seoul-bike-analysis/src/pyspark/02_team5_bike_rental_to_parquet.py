from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder.appName("bike_2015_2026_parquet").getOrCreate()

sc = spark.sparkContext
fs = sc._jvm.org.apache.hadoop.fs.FileSystem.get(
    sc._jvm.java.net.URI("s3://team5-big-data/"),
    sc._jsc.hadoopConfiguration(),
)

SKIP_YEARS = set()

for year in range(2015, 2027):
    if year in SKIP_YEARS:
        print(f"[SKIP] year={year} (지정된 스킵 연도)")
        continue

    in_path = f"s3://team5-big-data/l0/bike_rental_history/utf8_v2/year={year}/*.csv"
    out_path = f"s3://team5-big-data/l0/bike_rental_history/parquet/year={year}"

    year_dir = sc._jvm.org.apache.hadoop.fs.Path(
        f"s3://team5-big-data/l0/bike_rental_history/utf8_v2/year={year}/"
    )
    if not fs.exists(year_dir):
        print(f"[SKIP] year={year} 입력 폴더 없음")
        continue

    print(f"[START] year={year} 처리 중...")
    df = (
        spark.read.option("header", "true")
        .option("quote", '"')
        .option("escape", '"')
        .option("nullValue", "\\N")
        .option("multiLine", "false")
        .option("encoding", "UTF-8")
        .csv(in_path)
    )

    # 대여일시에서 월(01~12) 추출 (YYYY-MM-DD HH:mm:ss 형태 기준)
    df_with_month = df.withColumn(
        "month",
        F.date_format(F.to_timestamp(F.col("대여일시")), "MM")
    )

    (
        df_with_month.write.mode("overwrite")
        .partitionBy("month")
        .option("compression", "snappy")
        .parquet(out_path)
    )
    print(f"[DONE] year={year} 완료 -> {out_path}")