"""spark-submit analyse.py INPUT_URI OUTPUT_JSON"""
import json
import sys
from pathlib import Path
from pyspark.sql import SparkSession, Window, functions as F

spark = SparkSession.builder.appName("Academic performance").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
schema = "student string, dept string, subject string, exam int, internal int, attendance int"
raw = spark.read.option("header", True).schema(schema).csv(sys.argv[1])
valid = raw.filter(
    F.col("student").rlike("^(CSE|ECE|ISE)[0-9]{2}$")
    & (F.substring("student", 1, 3) == F.col("dept"))
    & F.col("subject").isin("Databases", "Networks", "Statistics")
    & F.col("exam").between(0, 100) & F.col("internal").between(0, 100)
    & F.col("attendance").between(0, 100))
unique = valid.distinct()
key = ["student", "subject"]
conflicts = unique.groupBy(*key).count().filter("count > 1")
clean = unique.join(conflicts, key, "left_anti").withColumn(
    "score", ((7 * F.col("exam") + 3 * F.col("internal")) / 10).cast("decimal(5,1)"))
students = clean.groupBy("dept", "student").agg(
    F.count("*").alias("courses"), F.sum(7*F.col("exam")+3*F.col("internal")).alias("points"),
    F.sum("attendance").alias("att_sum")).filter("courses = 3").withColumn(
    "mean", F.round(F.col("points")/30, 2)).withColumn(
    "support", (F.col("points") < 1500) | (F.col("att_sum") < 225))
def rows(frame):
    return [r.asDict() for r in frame.collect()]
result = {"audit":[raw.count(), valid.count(), unique.count(), clean.count(), students.count()]}
for dept in ["All", "CSE", "ECE", "ISE"]:
    s = students if dept == "All" else students.filter(F.col("dept") == dept)
    c = clean if dept == "All" else clean.filter(F.col("dept") == dept)
    ranked = s.withColumn("rank",F.dense_rank().over(Window.orderBy(F.desc("points"))))
    result[dept] = dict(subjects=rows(c.groupBy("subject").agg(F.round(F.avg("score"),2).cast("double").alias("mean")).orderBy("subject")),
        students=rows(ranked.orderBy("rank","student")))
Path(sys.argv[2]).write_text(json.dumps(result, indent=2))
spark.stop()

