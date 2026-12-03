-- Q3: Aggregation by movie
-- Engine: Apache Hive with Tez
-- Parameters: volume, output

USE movielens;

SET hive.execution.engine=tez;
SET hive.fetch.task.conversion=none;
SET hive.compute.query.using.stats=false;

INSERT OVERWRITE DIRECTORY '${hivevar:output}'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE

SELECT
    movie_id,
    COUNT(*) AS rating_count,
    AVG(rating) AS avg_rating
FROM ratings_${hivevar:volume}
GROUP BY movie_id;

