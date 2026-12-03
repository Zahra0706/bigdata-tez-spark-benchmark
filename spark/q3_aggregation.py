import argparse

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    IntegerType,
    LongType
)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--volume",
        required=True,
        choices=["100k", "500k", "1m"]
    )

    parser.add_argument(
        "--output",
        required=True
    )

    args = parser.parse_args()

    spark = (
        SparkSession.builder
        .appName(f"SparkSQL-Q3-Aggregation-{args.volume}")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        schema = StructType([
            StructField("user_id", IntegerType(), False),
            StructField("movie_id", IntegerType(), False),
            StructField("rating", IntegerType(), False),
            StructField(
                "rating_timestamp", LongType(), False
            )
        ])

        input_path = (
            "hdfs:///project/processed/movielens/"
            f"ratings/{args.volume}"
        )

        ratings = (
            spark.read
            .option("sep", "\t")
            .option("header", "false")
            .option("mode", "FAILFAST")
            .schema(schema)
            .csv(input_path)
        )

        ratings.createOrReplaceTempView("ratings")

        result = spark.sql("""
            SELECT
                movie_id,
                COUNT(*) AS rating_count,
                AVG(rating) AS avg_rating
            FROM ratings
            GROUP BY movie_id
        """)

        (
            result.write
            .mode("overwrite")
            .option("sep", "\t")
            .option("header", "false")
            .csv(args.output)
        )

        print("Q3 SPARK SQL: SUCCESS")
        print("Volume:", args.volume)
        print("Output:", args.output)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
