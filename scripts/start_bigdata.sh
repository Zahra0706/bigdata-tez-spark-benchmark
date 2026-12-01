#!/bin/bash

set -e

echo "===== START SSH ====="
sudo service ssh start

echo "===== START HDFS ====="
start-dfs.sh

echo "===== START YARN ====="
start-yarn.sh

echo "===== START JOB HISTORY SERVER ====="
mapred --daemon start historyserver

echo "===== JAVA PROCESSES ====="
jps

echo "===== HDFS STATUS ====="
hdfs dfs -ls /

echo "===== YARN STATUS ====="
yarn node -list

echo "===== MEMORY ====="
free -h
