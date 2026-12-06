"""Validate published metrics and independently reconcile workbook formula caches."""
import csv
import json
from math import isclose
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

OUT = Path("outputs")


def rows(name):
    with (OUT / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


arms = {row["arm"]: row for row in rows("arms.csv")}
assert {arm: (int(row["customers"]), int(float(row["conversions"])))
        for arm, row in arms.items()} == {
    "Control": (21306, 122), "Mens": (21307, 267), "Womens": (21387, 189)
}
for row in rows("effects.csv"):
    arm = arms[row["arm"]]
    control = arms["Control"]
    delta = 100 * (float(arm["conversion_rate"]) - float(control["conversion_rate"]))
    assert isclose(float(row["lift_pp"]), delta, abs_tol=1e-10)
    assert 0 < float(row["lower_pp"]) < delta < float(row["upper_pp"])
    assert float(row["adjusted_p"]) < .05
assert isclose(json.loads((OUT/"quality.json").read_text())["sample_ratio_mismatch_p"], .90369295756)
with ZipFile(OUT / "impact.xlsx") as workbook:
    root = ET.fromstring(workbook.read("xl/worksheets/sheet2.xml"))
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    cells = {cell.attrib["r"]: cell for cell in root.findall(".//s:c", ns)}
    for row in range(6, 12):
        def value(col):
            return float(cells[f"{col}{row}"].findtext("s:v", namespaces=ns))
        assert cells[f"I{row}"].find("s:f", ns) is not None
        assert isclose(value("I"), value("C")*(value("D")*value("G")-value("E"))-value("F"))
        assert isclose(value("J"), (value("E")+value("F")/value("C"))/value("D"))
print("Verified arm counts, conversion effects, allocation diagnostic and six scenario formula caches.")
