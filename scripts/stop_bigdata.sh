#!/bin/bash

echo "===== STOP JOB HISTORY SERVER ====="
mapred --daemon stop historyserver

echo "===== STOP YARN ====="
stop-yarn.sh

echo "===== STOP HDFS ====="
stop-dfs.sh

echo "===== REMAINING JAVA PROCESSES ====="
jps
