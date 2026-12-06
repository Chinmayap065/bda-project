# Student Academic Performance Analytics

Open Dashboard.html in a browser. It runs offline. Select a department in Overview. Open Student explorer to search by ID or filter support cases. Open Pipeline evidence to inspect the HDFS transcript and independent SQLite check. marks.csv is a synthetic teaching register.

## Reproduce on Windows

Use PowerShell in this folder with Docker Desktop running in Linux container mode and Python 3 installed. The first container run downloads its Apache image. Each Hadoop run formats only a fresh temporary directory inside its disposable container.

```powershell
python generate.py
docker run --rm --mount "type=bind,source=$($PWD.Path),target=/work" --entrypoint bash apache/hadoop:3.4.1 /work/hdfs-demo.sh
docker run --rm --mount "type=bind,source=$($PWD.Path),target=/work" apache/spark:3.5.3-scala2.12-java17-python3-ubuntu /opt/spark/bin/spark-submit --master "local[2]" --conf spark.sql.shuffle.partitions=4 /work/analyse.py /work/hdfs-readback.csv /work/spark-results.json
python verify.py spark-results.json
python -m pip install plotly==6.3.0
python dashboard.py
```

The HDFS stage persists its verified read-back to this folder before its container exits. Spark reads that copy. A live cluster can instead pass an accessible hdfs:// input URI to analyse.py. The JSON output path is local to the Spark driver. The verified demonstration uses Hadoop 3.4.1, Spark 3.5.3 and Plotly 6.3.0.

The expected audit is 184 raw records, 181 valid records, 180 distinct records, 180 unambiguous records and 60 complete students. Compare hdfs-log.txt and verification.txt with your output. The offline dashboard and spark-results.json are supplied for immediate use.

