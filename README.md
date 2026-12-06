# Student Academic Performance Analytics

An offline academic dashboard built with HDFS, PySpark and Plotly for the 2026 NIE experiential learning activity. The synthetic register contains 60 students in CSE, ECE and ISE.

## Run the application

Click **Code → Download ZIP** on GitHub and extract it. Open **Project/Dashboard.html** in Chrome or Edge. The dashboard includes its data and chart library, so no installation or server is needed.

## Give a demonstration

1. Start in **Overview** with **Department → All**. Show the 60 students and 15 review cases. Hover over the top-rank bars to show how CSE12 and ECE17 tie at 88.90.
2. Select **ISE**. The cohort changes to 20 students with a mean score of 73.00. Five students still meet a review threshold.
3. Select **ECE**, open **Student explorer**, choose **Support review only**, and search for **ECE20**. Explain why a student scoring 70.67 appears on the list. Their attendance is 73.67%, below the 75% cutoff.
4. Open **Pipeline evidence**. Trace the 184 input rows through cleaning to 180 valid subject records. Expand the HDFS log and the SQLite check to show how file integrity and analytical accuracy were independently checked.

## Project files

- [Narrated, captioned walkthrough](Project%20Walkthrough.mp4)
- [Experiential learning report](Experiential%20Learning%20Report.pdf)
- [Pipeline setup and reproduction commands](Project/README.md)
- [Application and source archive](Application%20and%20Source.zip)
