export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64
export HADOOP_HOME=$HOME/bigdata/hadoop
export TEZ_HOME=$HOME/bigdata/tez

export HADOOP_HEAPSIZE=1024

export HADOOP_CLASSPATH="$TEZ_HOME/conf:$TEZ_HOME/*:$TEZ_HOME/lib/*:$HADOOP_CLASSPATH"
