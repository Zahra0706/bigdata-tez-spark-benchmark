-- Q3: Aggregation by movie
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

grouped = GROUP ratings BY movie_id;

result = FOREACH grouped GENERATE
    group AS movie_id,
    COUNT(ratings) AS rating_count,
    AVG(ratings.rating) AS avg_rating;

STORE result INTO '$output'
    USING PigStorage('\t');

