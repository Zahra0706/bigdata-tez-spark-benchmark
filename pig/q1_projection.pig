-- Q1: Projection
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

result = FOREACH ratings GENERATE
    user_id,
    movie_id,
    rating;

STORE result INTO '$output'
    USING PigStorage('\t');
