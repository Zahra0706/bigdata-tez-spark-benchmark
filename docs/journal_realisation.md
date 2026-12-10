# Journal de réalisation du projet

## 30 novembre 2026

- Installation et validation de Hadoop 3.3.6.
- Configuration HDFS et YARN.
- Validation du WordCount MapReduce.
- Installation de Hive 4.0.1 et Tez 0.10.4.
- Configuration du Metastore Derby.
- Correction des problèmes de connexion Beeline.
- Correction du classpath Tez.
- Validation du WordCount Hive sur Tez.

## 1 décembre 2026

- Installation de Spark 3.5.8.
- Validation SparkPi sur YARN.
- Validation du WordCount Spark SQL.
- Installation de Pig 0.18.0.
- Configuration du JobHistory Server.
- Validation du WordCount Pig.
- Téléchargement de MovieLens 1M.
- Conversion des fichiers DAT en TSV.
- Préparation des volumes 100K, 500K et 1M.
- Chargement des données dans HDFS.

## Prochaines étapes

- Validation de la qualité des données.
- Création des tables Hive.
- Implémentation des requêtes comparatives.
- Benchmark.
- Pipeline Airflow.
- Dashboard Streamlit.

## Validation de la qualité des données MovieLens

- Contrôle de la volumétrie des datasets.
- Vérification de la complétude des données.
- Détection des doublons.
- Validation des notes et des identifiants.
- Contrôle de l'intégrité référentielle.
- Génération d'un rapport JSON de qualité.
- Vérification SHA256 des fichiers locaux et HDFS.
- Validation des trois volumes expérimentaux.


## Création et validation des tables Hive

- Création de la base de données movielens.
- Définition de cinq tables externes Hive.
- Association des tables aux fichiers TSV dans HDFS.
- Vérification des schémas et des types de données.
- Vérification des emplacements HDFS.
- Validation de la lecture des données.
- Contrôle des comptages avec Apache Tez.
- Vérification des applications dans YARN.


## Résolution du conflit Beeline

### Problème

La connexion JDBC Embedded échouait avec :

org/apache/hive/service/cli/thrift/EmbeddedThriftBinaryCLIService
Connection is already closed.

### Diagnostic

Conflit probable entre les exécutables Beeline fournis
par Apache Spark et Apache Hive dans la variable PATH.

### Solution

Utilisation explicite du client Hive :

"$HIVE_HOME/bin/beeline" -u "jdbc:hive2:///" -n "$USER"

Priorisation du répertoire Hive dans ~/.bashrc :

export PATH=$HIVE_HOME/bin:$PATH

### Résultats

- Connexion Hive 4.0.1 rétablie.
- Moteur Tez opérationnel.
- Cinq tables externes créées et validées.
- Application Tez terminée avec succès dans YARN.
- Comptages conformes aux fichiers MovieLens sources.


## Q1 - Projection

- Implementation HiveQL avec Tez.
- Implementation Spark SQL sur YARN.
- Implementation Pig Latin avec MapReduce.
- Validation sur le volume 100K.
- 100000 lignes produites par chaque moteur.
- Aucune ligne invalide.
- Empreintes SHA256 identiques a la reference.
- Applications YARN terminees avec succes.

## Q2 - Filtrage

- Selection des evaluations dont la note est >= 4.
- Implementation equivalente dans les trois moteurs.
- Utilisation d'une reference independante avec AWK.
- Validation des schemas et du nombre de lignes.
- Validation comparative par SHA256.
- Verification des applications YARN.


## Q3 - Aggregation des evaluations par film

- Implementation GROUP BY avec HiveQL et Tez.
- Implementation GROUP BY avec Spark SQL.
- Implementation GROUP et FOREACH avec Pig Latin.
- Calcul du nombre et de la moyenne des evaluations.
- Validation fonctionnelle sur le volume 100K.
- Construction d'une reference independante en Python.
- Comparaison exacte des identifiants et des comptages.
- Comparaison des moyennes avec une tolerance de 1e-9.
- Generation du rapport JSON de validation.
- Verification des applications YARN.


## Q4 - Jointure et agregation

- Lecture des datasets Ratings et Movies.
- Jointure interne sur movie_id.
- Agregation par identifiant et titre du film.
- Implementation HiveQL avec Tez.
- Implementation Spark SQL sur YARN.
- Implementation Pig Latin avec MapReduce.
- Validation fonctionnelle sur le volume 100K.
- Comparaison exacte des identifiants et des titres.
- Comparaison des comptages et des moyennes.
- Generation du rapport JSON de validation.
- Observation des plans et applications distribuees.

Les quatre traitements comparatifs Q1, Q2, Q3 et Q4
sont valides sur le volume 100K.


## Finalisation du benchmark experimental

- Six experiences pilotes realisees avec succes.
- 108 experiences officielles validees sur 109 tentatives.
- Correction du controle premature du statut YARN.
- Introduction du polling des applications distribuees.
- Reprise des experiences sans duplication.
- Validation automatique de chaque resultat.
- Nettoyage des sorties temporaires HDFS.
- Calcul de la moyenne, mediane et ecart-type.
- Calcul du coefficient de variation et du debit.
- Calcul du speedup par rapport a Hive/Tez.
- Generation du fichier summary.csv.
- Generation du rapport analysis_report.json.
- Conservation des mesures originales pour la tracabilite.


## Orchestration Apache Airflow

- Installation Apache Airflow 2.10.5 avec Python 3.10.
- Configuration SQLite et SequentialExecutor.
- Validation du DAG bigdata_healthcheck.
- Quatre taches de verification executees avec succes.
- Developpement du DAG movielens_etl.
- Orchestration des huit taches du pipeline.
- Extraction et transformation MovieLens.
- Validation de la qualite des donnees.
- Chargement HDFS idempotent.
- Verification des empreintes SHA256.
- Creation et validation des tables Hive avec Tez.
- Test de reproductibilite du pipeline.
- Conservation des 108 mesures du benchmark.


## Dashboard interactif Streamlit

- Installation de Streamlit 1.44.1.
- Utilisation de Pandas et Plotly.
- Creation d'un environnement virtuel independant.
- Chargement des 108 mesures experimentales.
- Exploitation des 36 groupes statistiques.
- Filtres par moteur, traitement et volume.
- Visualisation des temps d'execution.
- Analyse du speedup et du debit.
- Analyse de la variabilite des performances.
- Consultation des repetitions individuelles.
- Export des resultats au format CSV.
- Documentation du protocole et des limites.
- Publication du dashboard sur GitHub.

