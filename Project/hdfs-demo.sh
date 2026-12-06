#!/usr/bin/env bash
# Run inside a fresh, disposable Hadoop container with /work mounted.
set -euo pipefail
cd /work
export HADOOP_HOME="$(dirname "$(dirname "$(command -v hdfs)")")"
export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")"
conf=$(mktemp -d)
storage=$(mktemp -d)
cp -r "$HADOOP_HOME/etc/hadoop/." "$conf/"
export HADOOP_CONF_DIR="$conf"
cat > "$conf/core-site.xml" <<'XML'
<configuration><property><name>fs.defaultFS</name><value>hdfs://127.0.0.1:9000</value></property></configuration>
XML
cat > "$conf/hdfs-site.xml" <<XML
<configuration>
<property><name>dfs.replication</name><value>1</value></property>
<property><name>dfs.namenode.name.dir</name><value>file://$storage/name</value></property>
<property><name>dfs.datanode.data.dir</name><value>file://$storage/data</value></property>
</configuration>
XML
hdfs namenode -format -nonInteractive > /tmp/academic-format.log 2>&1
hdfs --daemon start namenode
hdfs --daemon start datanode
for i in {1..45}; do
  if hdfs dfsadmin -report 2>/dev/null | grep -q 'Live datanodes (1)'; then break; fi
  sleep 1
done
hdfs dfsadmin -safemode wait
hdfs dfs -mkdir -p /academic/input
hdfs dfs -put marks.csv /academic/input/
hdfs dfs -ls /academic/input
hdfs dfs -count /academic/input
hdfs dfs -cat /academic/input/marks.csv | head -c 800 || true
echo
hdfs fsck /academic/input -files -blocks
hdfs dfs -get /academic/input/marks.csv /tmp/academic-readback.csv
cmp marks.csv /tmp/academic-readback.csv
cp /tmp/academic-readback.csv hdfs-readback.csv
echo "PASS: HDFS read-back is byte-identical to the source."

