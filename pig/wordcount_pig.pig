
-- Chargement des données
lines = LOAD '/project/smoke/input'
        USING TextLoader()
        AS (line:chararray);

-- Découpage des lignes en mots
words = FOREACH lines
        GENERATE FLATTEN(TOKENIZE(line))
        AS word;

-- Regroupement par mot
grouped = GROUP words BY word;

-- Calcul des occurrences
counts = FOREACH grouped
         GENERATE group AS word,
         COUNT(words) AS occurrences;

-- Tri des résultats
sorted = ORDER counts BY word ASC;

-- Sauvegarde dans HDFS
STORE sorted INTO '/project/smoke/pig_output'
USING PigStorage(',');

