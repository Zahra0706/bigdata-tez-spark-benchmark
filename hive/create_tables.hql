
-- ==========================================
-- MovieLens database and external tables
-- ==========================================

CREATE DATABASE IF NOT EXISTS movielens
COMMENT 'MovieLens comparative benchmark database';

USE movielens;

-- ==========================================
-- Movies dimension
-- ==========================================

CREATE EXTERNAL TABLE IF NOT EXISTS movies (
    movie_id INT,
    title STRING,
    genres STRING
)
COMMENT 'MovieLens movies dimension'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/project/processed/movielens/movies';

-- ==========================================
-- Users dimension
-- ==========================================

CREATE EXTERNAL TABLE IF NOT EXISTS users (
    user_id INT,
    gender STRING,
    age INT,
    occupation INT,
    zip_code STRING
)
COMMENT 'MovieLens users dimension'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/project/processed/movielens/users';

-- ==========================================
-- Ratings: 100K
-- ==========================================

CREATE EXTERNAL TABLE IF NOT EXISTS ratings_100k (
    user_id INT,
    movie_id INT,
    rating INT,
    rating_timestamp BIGINT
)
COMMENT 'Benchmark dataset containing 100K ratings'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/project/processed/movielens/ratings/100k';

-- ==========================================
-- Ratings: 500K
-- ==========================================

CREATE EXTERNAL TABLE IF NOT EXISTS ratings_500k (
    user_id INT,
    movie_id INT,
    rating INT,
    rating_timestamp BIGINT
)
COMMENT 'Benchmark dataset containing 500K ratings'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/project/processed/movielens/ratings/500k';

-- ==========================================
-- Ratings: full dataset
-- ==========================================

CREATE EXTERNAL TABLE IF NOT EXISTS ratings_1m (
    user_id INT,
    movie_id INT,
    rating INT,
    rating_timestamp BIGINT
)
COMMENT 'Complete MovieLens 1M ratings dataset'
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/project/processed/movielens/ratings/1m';

SHOW TABLES;

