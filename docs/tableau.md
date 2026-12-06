# Tableau Public dashboard specification

Use the free Tableau Public desktop authoring app. Connect each CSV independently to preserve its grain. Use only the aggregate outputs for public visualization.

| Data source | Worksheet | Build |
| --- | --- | --- |
| arms.csv | Conversion by assignment | Arm on Rows, SUM(conversions) / SUM(customers) on Columns, rate formatted as percentage. Show conversions and customers in tooltips. |
| effects.csv | Campaign lift | Arm on Rows and AVG(lower_pp) on Columns with Gantt marks sized by AVG(upper_pp) minus AVG(lower_pp). Add AVG(lift_pp) as a synchronized dual-axis circle and add a zero reference line. |
| channels.csv | Historical channel | Channel on Rows, Arm on Columns, AVG(lift_pp) on Color and Label. Center the diverging color scale on zero. Include customer counts in tooltips. |

Use a 1,200 × 800 dashboard. Place conversion and interval views above the channel grid. Title the interval chart “Conversion lift vs. no email (percentage points)” and label intervals 97.5% per comparison. Label the channel grid exploratory. Compare Tableau totals and interval tooltips against the output CSVs before publishing. Tableau authoring and publication are pending. The repository includes a browser dashboard as a separately generated artifact.
