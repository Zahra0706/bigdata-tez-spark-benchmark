from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("SparkSQL-WordCount") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

print("Spark version:", spark.version)
print("Spark master:", spark.sparkContext.master)

df = spark.read.text(
    "hdfs://localhost:9000/project/smoke/input"
)

df.createOrReplaceTempView("smoke_words")

result = spark.sql("""
    SELECT word, COUNT(*) AS occurrences
    FROM (
        SELECT explode(split(value, ' ')) AS word
        FROM smoke_words
    ) t
    GROUP BY word
    ORDER BY word
""")

result.show(truncate=False)

result.write \
    .mode("overwrite") \
    .option("header", "false") \
    .csv("hdfs:///project/smoke/spark_output")

spark.stop()
