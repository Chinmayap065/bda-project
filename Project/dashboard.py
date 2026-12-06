"""Build the offline dashboard from the verified Spark export and HDFS evidence."""
import json
from pathlib import Path

import plotly.graph_objects as go
from plotly.offline import get_plotlyjs

ROOT = Path(__file__).resolve().parent


def charts(group):
    students = group["students"]
    leaders = [s for s in students if s["rank"] <= 3]
    subjects = group["subjects"]
    return [
        go.Bar(x=[s["subject"] for s in subjects], y=[s["mean"] for s in subjects],
               text=[f"{s['mean']:.2f}" for s in subjects], textposition="outside",
               marker_color="#277268", hovertemplate="%{x}<br>%{y:.2f} / 100<extra></extra>"),
        go.Bar(x=[s["student"] for s in leaders], y=[s["mean"] for s in leaders],
               customdata=[s["rank"] for s in leaders], text=[f"#{s['rank']}" for s in leaders],
               textposition="outside", marker_color="#42658e",
               hovertemplate="%{x}<br>Rank %{customdata} · %{y:.2f} / 100<extra></extra>"),
        go.Scatter(x=[s["att_sum"]/3 for s in students], y=[s["mean"] for s in students],
                   text=[s["student"] for s in students], mode="markers",
                   marker=dict(size=10, color=["#bf6336" if s["support"] else "#277268" for s in students]),
                   hovertemplate="%{text}<br>Attendance %{x:.2f}%<br>Score %{y:.2f}<extra></extra>")
    ]


data = json.loads((ROOT/"spark-results.json").read_text())
plots = {dept: [trace.to_plotly_json() for trace in charts(group)]
         for dept, group in data.items() if dept != "audit"}
payload = {"data": data, "plots": plots, "verification": (ROOT/"verification.txt").read_text(),
           "hdfs": (ROOT/"hdfs-log.txt").read_text()}
template = (ROOT/"dashboard-template.html").read_text(encoding="utf-8")
page = template.replace("/*PLOTLY*/", get_plotlyjs()).replace("/*DATA*/", json.dumps(payload).replace("</", "<\\/"))
(ROOT/"Dashboard.html").write_text(page, encoding="utf-8")
