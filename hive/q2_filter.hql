-- Q2: Filter positive ratings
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
    user_id,
    movie_id,
    rating,
    rating_timestamp
FROM ratings_${hivevar:volume}
WHERE rating >= 4;

