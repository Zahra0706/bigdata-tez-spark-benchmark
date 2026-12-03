-- Q4: Join and aggregation
-- Engine: Apache Pig with MapReduce

ratings = LOAD
    '/project/processed/movielens/ratings/$volume'
    USING PigStorage('\t')
    AS (
        user_id:int,
        movie_id:int,
        rating:int,
        rating_timestamp:long
    );

movies = LOAD
    '/project/processed/movielens/movies'
    USING PigStorage('\t')
    AS (
        movie_id:int,
        title:chararray,
        genres:chararray
    );

joined = JOIN
    ratings BY movie_id,
    movies BY movie_id;

projected = FOREACH joined GENERATE
    ratings::movie_id AS movie_id,
    movies::title AS title,
    ratings::rating AS rating;

grouped = GROUP projected BY (movie_id, title);

result = FOREACH grouped GENERATE
    FLATTEN(group) AS (movie_id, title),
    COUNT(projected) AS rating_count,
    AVG(projected.rating) AS avg_rating;

STORE result INTO '$output'
    USING PigStorage('\t');

