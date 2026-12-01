
SET hive.execution.engine=tez;
SET hive.fetch.task.conversion=none;

USE benchmark;

SELECT word, COUNT(*) AS occurrences
FROM smoke_words
LATERAL VIEW explode(split(line, ' ')) words AS word
GROUP BY word
ORDER BY word;

