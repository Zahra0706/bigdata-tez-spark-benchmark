-- Q4: Join and aggregation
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
    r.movie_id,
    m.title,
    COUNT(*) AS rating_count,
    AVG(r.rating) AS avg_rating

FROM ratings_${hivevar:volume} r

INNER JOIN movies m
    ON r.movie_id = m.movie_id

GROUP BY
    r.movie_id,
    m.title;

