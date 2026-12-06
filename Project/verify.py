"""Independent SQLite calculation. With a Spark JSON argument, verify every output."""
import csv
import json
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
db.execute("create table raw(student text,dept text,subject text,exam integer,internal integer,attendance integer)")
with (root/"marks.csv").open() as src:
    records = csv.reader(src)
    next(records)
    db.executemany("insert into raw values (?,?,?,?,?,?)", records)
db.executescript("""
create view valid as select * from raw where dept in ('CSE','ECE','ISE')
and student glob (dept || '[0-9][0-9]') and subject in ('Databases','Networks','Statistics')
and exam between 0 and 100 and internal between 0 and 100 and attendance between 0 and 100;
create view uniq as select distinct * from valid;
create view clean as select *,7*exam+3*internal as points from uniq
where (student,subject) in (select student,subject from uniq group by student,subject having count(*)=1);
create view cohort as select dept,student,count(*) as courses,sum(points) as points,
sum(attendance) as att_sum,round(sum(points)/30.0,2) as mean,
(sum(points)<1500 or sum(attendance)<225) as support from clean
group by dept,student having count(*)=3;
""")
def query(sql,args=()):
    return [dict(r) for r in db.execute(sql,args)]
result = {"audit":[db.execute("select count(*) from "+v).fetchone()[0] for v in ["raw","valid","uniq","clean","cohort"]]}
for dept in ["All","CSE","ECE","ISE"]:
    where, args = ("",()) if dept=="All" else (" where dept=?",(dept,))
    result[dept] = dict(subjects=query("select subject,((20*sum(points)+count(*))/(2*count(*)))/100.0 as mean from clean"+where+" group by subject order by subject",args),
        students=query("select *,dense_rank() over(order by points desc) as rank from cohort"+where+" order by rank,student",args))
if len(sys.argv)>1:
    actual=json.loads(Path(sys.argv[1]).read_text())
    assert actual==result, "Spark and SQLite outputs differ"
    print("PASS: audit, all subjects, all student scores, ranks and flags match in all four scopes.")
else:
    (root/"reference.json").write_text(json.dumps(result,indent=2))
print("Raw, valid, distinct, clean, complete students:",result["audit"])

