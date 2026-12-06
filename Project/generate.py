"""Create the reproducible teaching register, including four known defects."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rng = random.Random(2026)
subjects = ["Databases", "Networks", "Statistics"]
rows = []
for dept in ["CSE", "ECE", "ISE"]:
    for n in range(1, 21):
        ability = rng.randint(43, 88)
        for subject, offset in zip(subjects, [5, 0, -6]):
            marks = max(0, min(100, ability + offset + rng.randint(-9, 9)))
            internal = max(0, min(100, ability + rng.randint(-8, 12)))
            attendance = min(100, max(0, 48 + ability // 2 + rng.randint(-12, 10)))
            rows.append([dept + f"{n:02}", dept, subject, marks, internal, attendance])
rows += [rows[0][:], ["CSE99","CSE","Networks",101,70,83],
         ["ISE99","ISE","Statistics",60,"",85], ["","ECE","Networks",65,71,90]]
with (ROOT / "marks.csv").open("w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["student","dept","subject","exam","internal","attendance"])
    writer.writerows(rows)

