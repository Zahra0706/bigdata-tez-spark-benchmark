
SET hive.execution.engine=tez;
SET hive.fetch.task.conversion=none;

CREATE DATABASE IF NOT EXISTS benchmark;

USE benchmark;

CREATE EXTERNAL TABLE IF NOT EXISTS smoke_words (
    line STRING
)
STORED AS TEXTFILE
LOCATION '/project/smoke/input';

SELECT line, COUNT(*) AS occurrences
FROM smoke_words
GROUP BY line;

