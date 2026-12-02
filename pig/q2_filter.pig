-- Q2: Filter positive ratings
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

result = FILTER ratings BY rating >= 4;

STORE result INTO '$output'
    USING PigStorage('\t');

