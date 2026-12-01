
USE movielens;

SET hive.execution.engine=tez;
SET hive.fetch.task.conversion=none;
SET hive.compute.query.using.stats=false;

SELECT 'movies' AS dataset, COUNT(*) AS total
FROM movies

UNION ALL

SELECT 'users' AS dataset, COUNT(*) AS total
FROM users

UNION ALL

SELECT 'ratings_100k' AS dataset, COUNT(*) AS total
FROM ratings_100k

UNION ALL

SELECT 'ratings_500k' AS dataset, COUNT(*) AS total
FROM ratings_500k

UNION ALL

SELECT 'ratings_1m' AS dataset, COUNT(*) AS total
FROM ratings_1m;

