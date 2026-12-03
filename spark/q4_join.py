import argparse

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    IntegerType,
    LongType,
    StringType
)


def read_tsv(spark, path, schema):

    return (
        spark.read
        .option("sep", "\t")
        .option("header", "false")
        .option("quote", "")
        .option("encoding", "UTF-8")
        .option("mode", "FAILFAST")
        .schema(schema)
        .csv(path)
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
        .appName(f"SparkSQL-Q4-Join-{args.volume}")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:

        ratings_schema = StructType([
            StructField("user_id", IntegerType(), False),
            StructField("movie_id", IntegerType(), False),
            StructField("rating", IntegerType(), False),
            StructField(
                "rating_timestamp", LongType(), False
            )
        ])

        movies_schema = StructType([
            StructField("movie_id", IntegerType(), False),
            StructField("title", StringType(), False),
            StructField("genres", StringType(), False)
        ])

        base = "hdfs:///project/processed/movielens"

        ratings = read_tsv(
            spark,
            f"{base}/ratings/{args.volume}",
            ratings_schema
        )

        movies = read_tsv(
            spark,
            f"{base}/movies",
            movies_schema
        )

        ratings.createOrReplaceTempView("ratings")

        movies.createOrReplaceTempView("movies")

        result = spark.sql("""
            SELECT
                r.movie_id,
                m.title,
                COUNT(*) AS rating_count,
                AVG(r.rating) AS avg_rating
            FROM ratings r
            INNER JOIN movies m
                ON r.movie_id = m.movie_id
            GROUP BY
                r.movie_id,
                m.title
        """)

        (
            result.write
            .mode("overwrite")
            .option("sep", "\t")
            .option("header", "false")
            .option("quote", "")
            .option("encoding", "UTF-8")
            .option("ignoreLeadingWhiteSpace", "false")
            .option("ignoreTrailingWhiteSpace", "false")
            .csv(args.output)
        )

        print("Q4 SPARK SQL: SUCCESS")
        print("Volume:", args.volume)
        print("Output:", args.output)

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
