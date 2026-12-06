from html import escape
from pathlib import Path

import pandas as pd
import xlsxwriter

OUT = Path("outputs")
arms = pd.read_csv(OUT / "arms.csv")
effects = pd.read_csv(OUT / "effects.csv")
channels = pd.read_csv(OUT / "channels.csv")
cases = [("Low", 25000, .25, .12, 2000), ("Base", 100000, .40, .05, 2000),
         ("High", 200000, .50, .03, 2000)]

with xlsxwriter.Workbook(OUT / "impact.xlsx") as book:
    actuals = book.add_worksheet("Observed")
    model = book.add_worksheet("Scenarios")
    summary = book.add_worksheet("Dashboard")
    title = book.add_format({"bold": True, "font_size": 16, "font_color": "#143555"})
    money = book.add_format({"num_format": '$#,##0.00;($#,##0.00)'})
    editable = book.add_format({"font_color": "#1756A9", "bg_color": "#E7F1FF"})
    percent = book.add_format({"num_format": "0%", "font_color": "#1756A9", "bg_color": "#E7F1FF"})
    actuals.write("A2", "Observed two-week experiment", title)
    actuals.add_table("A4:E6", {"name":"ObservedEffects", "columns":[
        {"header": label} for label in ("Campaign","Revenue lift per customer","Lift (pp)","Lower (pp)","Upper (pp)")],
        "data": effects[["arm","incremental_revenue_per_customer","lift_pp","lower_pp","upper_pp"]].values.tolist()})
    actuals.set_column("A:A", 18)
    actuals.set_column("B:B", 28, money)
    actuals.set_column("C:E", 16)
    model.write("A2", "Two-week rollout scenarios", title)
    model.write("A3", "Blue cells are assumptions. Volume is eligible customers assigned to one campaign.")
    headers = ["Campaign","Scenario","Customers","Margin","Cost per email","Fixed cost",
               "Revenue / customer","Incremental sales","Net contribution","Break-even lift / customer"]
    model.add_table("A5:J11", {"columns":[{"header": header} for header in headers]})
    for row, (arm, scenario) in enumerate(
        ((arm, case) for arm in effects.itertuples() for case in cases), 5
    ):
        label, volume, margin, unit, fixed = scenario
        lift = arm.incremental_revenue_per_customer
        net = volume*(margin*lift-unit)-fixed
        excel = row+1
        model.write_row(row,0,[arm.arm,label])
        for col, value in enumerate((volume,margin,unit,fixed),2):
            model.write(row,col,value,percent if col == 3 else editable)
        model.write_formula(row,6,f'=INDEX(Observed!B5:B6,MATCH(A{excel},Observed!A5:A6,0))',money,lift)
        model.write_formula(row,7,f'=C{excel}*G{excel}',money,volume*lift)
        model.write_formula(row,8,f'=H{excel}*D{excel}-C{excel}*E{excel}-F{excel}',money,net)
        model.write_formula(row,9,f'=IF(OR(C{excel}=0,D{excel}=0),"",(E{excel}+F{excel}/C{excel})/D{excel})',
                            money,(unit+fixed/volume)/margin)
    model.set_column("A:J", 21)
    model.set_column("J:J", 28)
    model.freeze_panes(5,2)
    model.data_validation("C6:C11",{"validate":"integer","criteria":">=","value":0})
    model.data_validation("D6:D11",{"validate":"decimal","criteria":"between","minimum":0,"maximum":1})
    model.data_validation("E6:F11",{"validate":"decimal","criteria":">=","value":0})
    model.conditional_format("I6:I11",{"type":"3_color_scale"})
    summary.write("A2","Campaign contribution by scenario",title)
    chart = book.add_chart({"type":"column"})
    for arm,start in (("Mens",6),("Womens",9)):
        chart.add_series({"name":arm,"categories":"=Scenarios!$B$6:$B$8",
                          "values":f"=Scenarios!$I${start}:$I${start+2}"})
    chart.set_y_axis({"name":"Net contribution (USD)","num_format":"$#,##0"})
    summary.insert_chart("A4",chart)

rows = "".join(f"<tr><th>{escape(a.arm)}</th><td>{a.customers:,}</td><td>{a.visits:,.0f}</td>"
               f"<td>{a.conversions:,.0f}</td><td>{a.conversion_rate:.2%}</td></tr>" for a in arms.itertuples())
results = "".join(f"<tr><th>{escape(a.arm)}</th><td>{a.lift_pp:+.3f} pp</td>"
                  f"<td>{a.lower_pp:.3f} to {a.upper_pp:.3f}</td><td>{a.adjusted_p:.3g}</td>"
                  f"<td>${a.incremental_revenue_per_customer:.2f}</td></tr>" for a in effects.itertuples())
channel_rows = "".join(f"<tr><th>{escape(a.channel)}</th><td>{escape(a.arm)}</td><td>{a.customers:,}</td>"
                       f"<td>{a.conversion_rate:.2%}</td><td>{a.lift_pp:+.3f}</td></tr>" for a in channels.itertuples())
Path("dashboard/index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>ExperimentIQ</title>
<style>
body{{margin:0;background:#eef3f8;color:#182b43;font:16px system-ui}}
main{{max-width:980px;margin:auto;padding:36px 20px}}header{{background:#122c4b;color:white;padding:24px;border-radius:12px}}
section{{margin-top:22px;background:white;padding:20px;border-radius:12px;overflow:auto}}
h1,h2{{margin:0 0 12px}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}
td,th{{padding:10px;text-align:left;border-bottom:1px solid #dde6ef}}thead{{background:#ecf5fc}}
</style><main><header><h1>ExperimentIQ</h1><p>Hillstrom email experiment · 64,000 assigned customers · two-week outcomes</p></header>
<section><h2>Conversion by assignment</h2><table><thead><tr><th>Arm</th><th>Customers</th><th>Visits</th>
<th>Purchases</th><th>Rate</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Campaign effect vs. no email</h2><table><thead><tr><th>Arm</th><th>Lift</th><th>97.5% CI (pp)</th>
<th>Adjusted p</th><th>Revenue lift / customer</th></tr></thead><tbody>{results}</tbody></table></section>
<section><h2>Historical purchase channel</h2><p>Exploratory breakdown. Lift is relative to control within each channel.</p>
<table><thead><tr><th>Channel</th><th>Arm</th><th>Customers</th><th>Rate</th><th>Lift (pp)</th></tr></thead>
<tbody>{channel_rows}</tbody></table></section></main></html>""", encoding="utf-8")
