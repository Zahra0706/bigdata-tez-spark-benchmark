# Étude comparative des performances Apache Tez et Apache Spark

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Hadoop](https://img.shields.io/badge/Hadoop-3.3.6-blue)
![Hive](https://img.shields.io/badge/Hive-4.0.1-yellow)
![Tez](https://img.shields.io/badge/Tez-0.10.4-green)
![Spark](https://img.shields.io/badge/Spark-3.5.8-orange)
![Pig](https://img.shields.io/badge/Pig-0.18.0-purple)
![Python](https://img.shields.io/badge/Python-3.10-blue)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-E95420)

## 1. Présentation du projet

Ce projet académique s'inscrit dans le cadre de la formation
en Ingénierie Informatique et Technologies Émergentes,
option Big Data, à l'École Nationale des Sciences Appliquées
d'El Jadida (ENSAJ).

Il porte sur l'étude comparative des performances des moteurs
de traitement distribué Apache Tez et Apache Spark à travers
l'implémentation de traitements équivalents en HiveQL,
Spark SQL et Pig Latin.

L'étude repose sur une infrastructure Hadoop Single Node
déployée manuellement sous Ubuntu WSL2 et sur le dataset
MovieLens 1M.

Apache Pig, exécuté en mode MapReduce, constitue une référence
supplémentaire pour la comparaison expérimentale.

## 2. Problématique

Comment les moteurs Apache Tez, Apache Spark et MapReduce
se comportent-ils face à des traitements de données
équivalents, pour différents volumes de données, dans
un environnement disposant de ressources limitées ?

## 3. Objectifs

- Déployer une infrastructure Big Data fonctionnelle.
- Configurer Hadoop, HDFS et YARN.
- Intégrer Apache Hive avec Apache Tez.
- Exécuter Spark SQL et Apache Pig sur YARN.
- Préparer et valider un dataset réel.
- Implémenter des traitements équivalents.
- Comparer les performances des différents moteurs.
- Automatiser un pipeline ETL avec Apache Airflow.
- Visualiser les résultats à travers un dashboard Streamlit.
- Documenter les étapes, difficultés et solutions.

## 4. Architecture du projet

L'architecture cible repose sur un stockage HDFS commun
et une gestion centralisée des ressources par YARN.

```mermaid
flowchart TD
    A[Dataset MovieLens 1M] --> B[Preparation des donnees]
    AF[Airflow - Orchestration ETL] -.-> B
    B --> C[HDFS]

    C --> D[HiveQL]
    C --> E[Spark SQL]
    C --> F[Pig Latin]

    D --> G[Apache Tez]
    E --> H[Apache Spark]
    F --> I[MapReduce]

    Y[YARN - Gestion des ressources] -.-> G
    Y -.-> H
    Y -.-> I

    G --> J[Resultats et mesures]
    H --> J
    I --> J

    J --> K[Benchmark comparatif]
    K --> L[Dashboard Streamlit]
```

Airflow, le benchmark automatise et Streamlit constituent
des composants prevus dans l'architecture finale.

## 5. Technologies utilisees

| Technologie | Version | Role |
|---|---|---|
| Ubuntu WSL2 | 22.04.5 LTS | Environnement Linux |
| OpenJDK | 8u514 | Environnement Java |
| Apache Hadoop | 3.3.6 | Infrastructure Big Data |
| HDFS | 3.3.6 | Stockage distribue |
| YARN | 3.3.6 | Gestion des ressources |
| MapReduce | 3.3.6 | Traitement distribue |
| Apache Hive | 4.0.1 | Requetes HiveQL |
| Apache Tez | 0.10.4 | Moteur d'execution Hive |
| Apache Spark | 3.5.8 | Traitement distribue et Spark SQL |
| Scala | 2.12.18 | Environnement Spark |
| Apache Pig | 0.18.0 | Traitements Pig Latin |
| Apache Derby | Metastore Hive | Gestion des metadonnees |
| Python | 3.10.12 | Preparation et automatisation |
| Apache Airflow | 2.10.5 (prevu) | Orchestration ETL |
| Streamlit | 1.44.1 (prevu) | Visualisation |

## 6. Environnement experimental

Le projet est realise sur une seule machine.

| Ressource | Configuration |
|---|---|
| Memoire physique | 16 Go |
| Memoire allouee a WSL2 | 9 Go |
| Processeurs alloues a WSL2 | 4 |
| Swap WSL2 | 2 Go |
| Architecture Hadoop | Single Node / Pseudo-distribuee |
| Memoire disponible pour YARN | 4096 Mo |
| YARN vCores | 4 |
| Replication HDFS | 1 |
| Spark Executor | 1 |
| Spark Executor Memory | 1 Go |
| Spark Executor Cores | 2 |
| Tez AM Memory | 1024 Mo |
| Tez Task Memory | 1024 Mo |

Les traitements comparatifs seront executes successivement
afin de limiter la concurrence entre les moteurs.

## 7. Dataset MovieLens 1M

MovieLens 1M est un dataset public fourni par GroupLens,
contenant des evaluations de films par des utilisateurs.

Source officielle :
https://grouplens.org/datasets/movielens/1m/

### Composition

| Fichier | Nombre d'enregistrements |
|---|---:|
| ratings.dat | 1 000 209 |
| movies.dat | 3 883 |
| users.dat | 6 040 |

### Schema des donnees

**Ratings**

- user_id
- movie_id
- rating
- rating_timestamp

**Movies**

- movie_id
- title
- genres

**Users**

- user_id
- gender
- age
- occupation
- zip_code

### Preparation

Les fichiers d'origine utilisent le separateur `::`.

Ils sont convertis en fichiers TSV UTF-8 sans en-tete
afin de garantir une lecture commune par Hive, Spark et Pig.

Trois volumes de donnees sont prepares :

| Volume | Nombre d'evaluations |
|---|---:|
| Small | 100 000 |
| Medium | 500 000 |
| Large | 1 000 209 |

Les sous-ensembles sont construits a partir des premieres
lignes du fichier Ratings original.

### Organisation dans HDFS

```text
/project/
├── raw/
│   └── movielens/
├── processed/
│   └── movielens/
│       ├── movies/
│       ├── users/
│       └── ratings/
│           ├── 100k/
│           ├── 500k/
│           └── 1m/
└── results/
```

Les fichiers du dataset ne sont pas distribues dans ce depot.
Ils doivent etre telecharges depuis la source officielle,
dans le respect des conditions d'utilisation de GroupLens.

## 8. Structure du projet

```text
bigdata-tez-spark-benchmark/
├── config/       # Configurations des technologies
├── data/         # Documentation et donnees locales ignorees
├── scripts/      # Scripts de demarrage et preparation
├── hive/         # Requetes HiveQL
├── spark/        # Programmes Spark SQL et PySpark
├── pig/          # Scripts Pig Latin
├── benchmark/    # Automatisation des experiences
├── airflow/      # Pipeline ETL et DAG
├── dashboard/    # Application Streamlit
├── results/      # Resultats experimentaux
├── docs/         # Tutoriel, captures et references
├── .gitignore
└── README.md
```

Certains dossiers correspondent aux composants qui seront
ajoutes au cours du developpement.

## 9. Installation et execution

### Prerequis

- Ubuntu 22.04 sous WSL2 ou environnement Linux equivalent.
- Java 8.
- Python 3.10.
- Hadoop, Hive, Tez, Spark et Pig configures.
- Variables d'environnement des technologies initialisees.

Les fichiers de configuration sont conserves dans `config/`.

Le tutoriel complet d'installation sera disponible dans
le dossier `docs/`.

### Cloner le depot

```bash
git clone https://github.com/Zahra0706/bigdata-tez-spark-benchmark.git
cd bigdata-tez-spark-benchmark
```

Les scripts actuels supposent que le projet se trouve dans
`$HOME/bigdata-project` et que les outils sont installes
dans `$HOME/bigdata`.

Pour conserver cette organisation, il est possible de cloner
directement le depot vers le chemin attendu :

```bash
git clone https://github.com/Zahra0706/bigdata-tez-spark-benchmark.git ~/bigdata-project
cd ~/bigdata-project
```

Les deux commandes de clonage sont des alternatives.

### Demarrer l'infrastructure

```bash
bash scripts/start_bigdata.sh
```

### Verifier les services

```bash
jps
hdfs dfs -ls /
yarn node -list
```

### Interfaces web

| Service | URL |
|---|---|
| HDFS NameNode | http://localhost:9870 |
| YARN ResourceManager | http://localhost:8088 |
| MapReduce JobHistory | http://localhost:19888 |

### Preparer le dataset

```bash
mkdir -p data
cd data

wget https://files.grouplens.org/datasets/movielens/ml-1m.zip
unzip ml-1m.zip

cd ..
python3 scripts/prepare_movielens.py
```

Le chargement HDFS doit ensuite respecter l'arborescence
presentee dans la section Dataset.

### Arreter l'infrastructure

```bash
bash scripts/stop_bigdata.sh
```

## 10. Validation de l'infrastructure

Un test WordCount a ete execute avec quatre implementations :

- Hadoop MapReduce.
- HiveQL avec Apache Tez.
- Spark SQL sur YARN.
- Pig Latin avec MapReduce.

### Resultats obtenus

| Mot | MapReduce | Hive Tez | Spark SQL | Pig Latin |
|---|---:|---:|---:|---:|
| hadoop | 2 | 2 | 2 | 2 |
| spark | 3 | 3 | 3 | 3 |
| tez | 2 | 2 | 2 | 2 |

Les resultats identiques confirment l'equivalence
fonctionnelle de ces premiers traitements.

Les tests SparkPi, Hive Tez et Pig ont egalement ete
valides par leurs executions sur YARN.

## 11. Traitements comparatifs prevus

| ID | Traitement | Operation principale |
|---|---|---|
| Q1 | Projection des colonnes utiles | SELECT |
| Q2 | Selection des evaluations positives | FILTER |
| Q3 | Nombre et moyenne des notes par film | GROUP BY |
| Q4 | Statistiques avec les titres des films | JOIN et GROUP BY |

Chaque traitement sera implemente dans les trois technologies
HiveQL, Spark SQL et Pig Latin.

## 12. Methodologie du benchmark

Le protocole experimental previsionnel comprend :

- 3 technologies de traitement.
- 4 requetes equivalentes.
- 3 volumes de donnees.
- 3 repetitions par configuration.
- 108 executions mesurees au total.

Les indicateurs etudies comprendront notamment :

- Temps d'execution.
- Temps moyen et variabilite des mesures.
- Debit de traitement.
- Evolution des performances selon le volume.
- Equivalence fonctionnelle des resultats.

Les mesures seront enregistrees dans un fichier CSV
et exploitees dans le dashboard Streamlit.

Aucun resultat de benchmark final n'est encore disponible.

## 13. Orchestration ETL

Le pipeline Airflow prevu automatisera les etapes suivantes :

1. Extraction du dataset.
2. Transformation des donnees.
3. Validation de la qualite des donnees.
4. Chargement des fichiers dans HDFS.
5. Verification du chargement.

## 14. Visualisation des resultats

Le dashboard Streamlit prevu permettra de comparer :

- Les temps d'execution par technologie.
- Les performances selon le volume de donnees.
- Les performances par type de traitement.
- La variabilite des mesures experimentales.

## 15. Difficultes techniques rencontrees

| Probleme | Solution appliquee |
|---|---|
| Limitations de Cloudera QuickStart | Migration vers Ubuntu WSL2 |
| Beeline sans connexion JDBC | Connexion JDBC Embedded |
| DAGAppMaster introuvable | Deploiement des bibliotheques Tez dans HDFS |
| Configuration Tez non disponible dans Hive | Ajout des proprietes dans hive-site.xml |
| Connexion HDFS et YARN refusee | Redemarrage des services Hadoop |
| JobHistory Server indisponible | Configuration et demarrage du service |

Ces difficultes seront detaillees dans le rapport tutoriel.

## 16. Limites experimentales

L'environnement utilise est une architecture Single Node.

Le volume maximal des evaluations MovieLens represente
environ 20,6 Mio apres transformation en TSV.

Les resultats permettront donc d'etudier le comportement
des moteurs dans un environnement a ressources limitees,
mais ne pourront pas etre generalises directement a un
cluster Big Data de production.

Les sous-ensembles de ratings ne constituent pas un
echantillonnage aleatoire representatif.

## 17. Etat d'avancement

- [x] Installation de l'environnement Ubuntu WSL2
- [x] Installation Java et Hadoop
- [x] Configuration HDFS et YARN
- [x] Installation Hive et Tez
- [x] Validation Hive Tez
- [x] Installation et validation Spark SQL
- [x] Installation et validation Apache Pig
- [x] Configuration JobHistory Server
- [x] Telechargement MovieLens 1M
- [x] Preparation des trois volumes
- [x] Chargement des donnees dans HDFS
- [ ] Validation approfondie de la qualite des donnees
- [ ] Creation des tables Hive MovieLens
- [ ] Implementation des traitements comparatifs
- [ ] Automatisation du benchmark
- [ ] Pipeline ETL Airflow
- [ ] Dashboard Streamlit
- [ ] Rapport tutoriel
- [ ] Video demonstrative

## 18. Livrables

1. Dossier des installations et configurations.
2. Depot GitHub documente et reproductible.
3. Video demonstrative de 10 minutes maximum.
4. Rapport sous forme de tutoriel.
5. Dossier de references techniques et scientifiques.

Les documents seront completes progressivement dans `docs/`.

## 19. References

- [Apache Hadoop](https://hadoop.apache.org/)
- [Apache Hive](https://hive.apache.org/)
- [Apache Tez](https://tez.apache.org/)
- [Apache Spark](https://spark.apache.org/)
- [Apache Pig](https://pig.apache.org/)
- [Apache Airflow](https://airflow.apache.org/)
- [Streamlit](https://docs.streamlit.io/)
- [GroupLens MovieLens](https://grouplens.org/datasets/movielens/1m/)
- [Microsoft WSL](https://learn.microsoft.com/windows/wsl/)

## 20. Auteurs

Projet academique realise a l'ENSA El Jadida.

**Filiere :** Ingenierie Informatique et Technologies Emergentes

**Option :** Big Data

**Annee universitaire :** 2026-2027

- Zahra Chokri
- Second membre du binome : a completer

---

Projet academique en cours de developpement.
