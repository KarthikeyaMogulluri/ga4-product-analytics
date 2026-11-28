"""Generate the Power BI Project (PBIP) for the GA4 analysis: semantic model (TMDL) + one report page.

Run:  python powerbi/build_pbip.py [path-to-data-folder] [--force]
Then open powerbi/GA4Funnel.pbip in Power BI Desktop and click Refresh.

The model reads the same two Parquet files the Python analysis uses, applies the
same channel mapping, and defines the same metrics as DAX measures, so the Power BI
numbers can be checked against reports/findings.md.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "GA4Funnel"
ARGS = [a for a in sys.argv[1:] if a != "--force"]
FORCE = "--force" in sys.argv
DATA = Path(ARGS[0]).resolve() if ARGS else HERE.parent / "data"
TAB = "\t"


_counter = iter(range(1, 10**6))


def gid() -> str:
    """Deterministic lineage tags, so regenerating the project doesn't churn every file."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"ga4funnel/{next(_counter)}"))


def column(name, dtype, fmt=None, summarize="none", source=None) -> str:
    lines = [f"{TAB}column {quote(name)}", f"{TAB*2}dataType: {dtype}"]
    if fmt:
        lines.append(f"{TAB*2}formatString: {fmt}")
    lines += [f"{TAB*2}lineageTag: {gid()}", f"{TAB*2}summarizeBy: {summarize}", f"{TAB*2}sourceColumn: {source or name}", ""]
    return "\n".join(lines)


def measure(name, dax, fmt) -> str:
    return "\n".join([f"{TAB}measure {quote(name)} = {dax}", f"{TAB*2}formatString: {fmt}", f"{TAB*2}lineageTag: {gid()}", ""])


def partition(name, m_lines: list[str]) -> str:
    body = "\n".join(f"{TAB*4}{l}" for l in m_lines)
    return "\n".join([f"{TAB}partition {quote(name)} = m", f"{TAB*2}mode: import", f"{TAB*2}source =", body, ""])


def quote(name: str) -> str:
    return f"'{name}'" if any(c in name for c in " ()/-.") else name


SESSIONS_M = [
    "let",
    '    Source = Parquet.Document(File.Contents(DataFolder & "sessions.parquet")),',
    '    Kept = Table.SelectColumns(Source, {"user_pseudo_id", "session_id", "session_date", "session_number", "device", "country",',
    '        "first_medium", "engaged", "viewed_item", "added_to_cart", "began_checkout", "added_payment", "purchased", "revenue_usd"}),',
    '    Typed = Table.TransformColumnTypes(Kept, {{"user_pseudo_id", type text}, {"session_id", Int64.Type}, {"session_date", type date},',
    '        {"session_number", Int64.Type}, {"device", type text}, {"country", type text}, {"first_medium", type text}, {"engaged", Int64.Type},',
    '        {"viewed_item", Int64.Type}, {"added_to_cart", Int64.Type}, {"began_checkout", Int64.Type}, {"added_payment", Int64.Type},',
    '        {"purchased", Int64.Type}, {"revenue_usd", type number}}),',
    '    Channel = Table.AddColumn(Typed, "channel", each',
    '        if [first_medium] = "organic" then "Organic search"',
    '        else if List.Contains({"cpc", "ppc", "paidsearch"}, [first_medium]) then "Paid search"',
    '        else if [first_medium] = "referral" then "Referral"',
    '        else if [first_medium] = "(none)" then "Direct"',
    '        else if [first_medium] = null or List.Contains({"<Other>", "(data deleted)"}, [first_medium]) then "Unknown (obfuscated)"',
    '        else "Other", type text),',
    '    Visitor = Table.AddColumn(Channel, "visitor_type", each if [session_number] = 1 then "New users" else "Returning users", type text)',
    "in",
    "    Visitor",
]

ITEMS_M = [
    "let",
    '    Source = Parquet.Document(File.Contents(DataFolder & "items.parquet")),',
    '    Typed = Table.TransformColumnTypes(Source, {{"day", type date}, {"event_name", type text}, {"item_category", type text},',
    '        {"item_events", Int64.Type}, {"quantity", Int64.Type}, {"revenue_usd", type number}})',
    "in",
    "    Typed",
]

DATE_M = [
    "let",
    "    Dates = List.Dates(#date(2020, 11, 1), Duration.Days(#date(2021, 1, 31) - #date(2020, 11, 1)) + 1, #duration(1, 0, 0, 0)),",
    '    T = Table.FromList(Dates, Splitter.SplitByNothing(), type table [Date = date]),',
    '    Month = Table.AddColumn(T, "Month", each Date.ToText([Date], "yyyy-MM"), type text),',
    '    Week = Table.AddColumn(Month, "Week start", each Date.StartOfWeek([Date], Day.Monday), type date)',
    "in",
    "    Week",
]

STEPS_M = [
    "let",
    '    T = #table(type table [Order = Int64.Type, Step = text], {{1, "Sessions"}, {2, "Viewed a product"}, {3, "Added to cart"},',
    '        {4, "Began checkout"}, {5, "Entered payment"}, {6, "Purchased"}})',
    "in",
    "    T",
]

MEASURES = [
    ("Session Count", "COUNTROWS(Sessions)", "#,0"),
    ("Users", "DISTINCTCOUNT(Sessions[user_pseudo_id])", "#,0"),
    ("Purchasing Sessions", "SUM(Sessions[purchased])", "#,0"),
    ("Conversion Rate", "DIVIDE([Purchasing Sessions], [Session Count])", "0.00%"),
    # Wilson 95% interval, the same formula as ga4/analysis.py
    ("Conversion CI Low",
     "VAR n = [Session Count] VAR p = DIVIDE([Purchasing Sessions], n) VAR z = 1.96 "
     "RETURN IF(n = 0, BLANK(), (p + z*z/(2*n) - z*SQRT(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n))", "0.00%"),
    ("Conversion CI High",
     "VAR n = [Session Count] VAR p = DIVIDE([Purchasing Sessions], n) VAR z = 1.96 "
     "RETURN IF(n = 0, BLANK(), (p + z*z/(2*n) + z*SQRT(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n))", "0.00%"),
    ("Revenue", "SUM(Sessions[revenue_usd])", "\\$#,0"),
    ("Revenue per Session", "DIVIDE([Revenue], [Session Count])", "\\$#,0.00"),
    ("Average Order", "DIVIDE([Revenue], [Purchasing Sessions])", "\\$#,0.00"),
    ("Engagement Rate", "AVERAGE(Sessions[engaged])", "0.0%"),
    ("Viewed Product", "SUM(Sessions[viewed_item])", "#,0"),
    ("Added to Cart (closed)", "SUMX(Sessions, Sessions[viewed_item] * Sessions[added_to_cart])", "#,0"),
    ("Began Checkout (closed)", "SUMX(Sessions, Sessions[viewed_item] * Sessions[added_to_cart] * Sessions[began_checkout])", "#,0"),
    ("Entered Payment (closed)",
     "SUMX(Sessions, Sessions[viewed_item] * Sessions[added_to_cart] * Sessions[began_checkout] * Sessions[added_payment])", "#,0"),
    ("Purchased (closed)",
     "SUMX(Sessions, Sessions[viewed_item] * Sessions[added_to_cart] * Sessions[began_checkout] * Sessions[added_payment] * Sessions[purchased])", "#,0"),
    ("Funnel Sessions",
     "SWITCH(SELECTEDVALUE('Funnel Steps'[Order]), 1, [Session Count], 2, [Viewed Product], 3, [Added to Cart (closed)], "
     "4, [Began Checkout (closed)], 5, [Entered Payment (closed)], 6, [Purchased (closed)])", "#,0"),
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def semantic_model(root: Path) -> None:
    sm = root / f"{NAME}.SemanticModel"
    write(sm / "definition.pbism", json.dumps({"version": "4.0", "settings": {}}, indent=2))
    d = sm / "definition"
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n\n")
    write(d / "model.tmdl", "\n".join([
        "model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
        "ref table Sessions", "ref table Items", "ref table Date", "ref table 'Funnel Steps'", "", ""]))
    folder = str(DATA).rstrip("\\/") + "\\"
    write(d / "expressions.tmdl", "\n".join([
        f'expression DataFolder = "{folder}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {gid()}", "", "\tannotation PBI_ResultType = Text", "", ""]))
    sessions = [f"table Sessions", f"\tlineageTag: {gid()}", ""]
    sessions += [measure(n, dax, fmt) for n, dax, fmt in MEASURES]
    sessions += [column("user_pseudo_id", "string"), column("session_id", "int64", "0"),
                 column("session_date", "dateTime", "Long Date"), column("session_number", "int64", "0"),
                 column("device", "string"), column("country", "string"), column("first_medium", "string"),
                 column("engaged", "int64", "0", "sum"), column("viewed_item", "int64", "0", "sum"),
                 column("added_to_cart", "int64", "0", "sum"), column("began_checkout", "int64", "0", "sum"),
                 column("added_payment", "int64", "0", "sum"), column("purchased", "int64", "0", "sum"),
                 column("revenue_usd", "double", "\\$#,0.00", "sum"), column("channel", "string"),
                 column("visitor_type", "string"), partition("Sessions", SESSIONS_M)]
    write(d / "tables" / "Sessions.tmdl", "\n".join(sessions) + "\n")
    items = ["table Items", f"\tlineageTag: {gid()}", "",
             measure("Category Revenue", "CALCULATE(SUM(Items[revenue_usd]), Items[event_name] = \"purchase\")", "\\$#,0"),
             column("day", "dateTime", "Long Date"), column("event_name", "string"), column("item_category", "string"),
             column("item_events", "int64", "0", "sum"), column("quantity", "int64", "0", "sum"),
             column("revenue_usd", "double", "\\$#,0.00", "sum"), partition("Items", ITEMS_M)]
    write(d / "tables" / "Items.tmdl", "\n".join(items) + "\n")
    date = ["table Date", f"\tlineageTag: {gid()}", "\tdataCategory: Time", "",
            column("Date", "dateTime", "Long Date").replace("\t\tsummarizeBy: none", "\t\tisKey\n\t\tsummarizeBy: none"),
            column("Month", "string"), column("Week start", "dateTime", "Long Date"), partition("Date", DATE_M)]
    write(d / "tables" / "Date.tmdl", "\n".join(date) + "\n")
    steps = ["table 'Funnel Steps'", f"\tlineageTag: {gid()}", "",
             column("Order", "int64", "0"), column("Step", "string").replace("\t\tsourceColumn: Step", "\t\tsortByColumn: Order\n\t\tsourceColumn: Step"),
             partition("Funnel Steps", STEPS_M)]
    write(d / "tables" / "Funnel Steps.tmdl", "\n".join(steps) + "\n")
    write(d / "relationships.tmdl", "\n".join([
        f"relationship {gid()}", "\tfromColumn: Sessions.session_date", "\ttoColumn: Date.Date", "",
        f"relationship {gid()}", "\tfromColumn: Items.day", "\ttoColumn: Date.Date", "", ""]))


# ------------------------------------------------------------------ report (legacy report.json layout)

def _measure_select(entity, prop, alias="m"):
    return {"Measure": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}, "Name": f"{entity}.{prop}"}


def _column_select(entity, prop, alias):
    return {"Column": {"Expression": {"SourceRef": {"Source": alias}}, "Property": prop}, "Name": f"{entity}.{prop}"}


def visual(name, vtype, x, y, w, h, projections: dict, froms: list, selects: list, title: str, extra_objects=None):
    cfg = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
        "singleVisual": {
            "visualType": vtype,
            "projections": projections,
            "prototypeQuery": {"Version": 2, "From": froms, "Select": selects},
            "vcObjects": {"title": [{"properties": {
                "show": {"expr": {"Literal": {"Value": "true"}}},
                "text": {"expr": {"Literal": {"Value": json.dumps(title).replace('"', "'")}}}}}]},
        },
    }
    if extra_objects:
        cfg["singleVisual"]["objects"] = extra_objects
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg), "filters": "[]"}


def report(root: Path) -> None:
    rp = root / f"{NAME}.Report"
    write(rp / "definition.pbir", json.dumps({"version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}}, indent=2))
    S = [{"Name": "m", "Entity": "Sessions", "Type": 0}]
    cards = []
    for i, (meas, title) in enumerate([("Session Count", "Sessions"), ("Conversion Rate", "Conversion rate"),
                                       ("Revenue", "Revenue"), ("Average Order", "Average order")]):
        cards.append(visual(f"card{i}", "card", 20 + i * 310, 20, 290, 110, {"Values": [{"queryRef": f"Sessions.{meas}"}]},
                            S, [_measure_select("Sessions", meas)], title))
    funnel = visual("funnel", "funnel", 20, 150, 610, 330,
                    {"Category": [{"queryRef": "Funnel Steps.Step"}], "Y": [{"queryRef": "Sessions.Funnel Sessions"}]},
                    [{"Name": "f", "Entity": "Funnel Steps", "Type": 0}, {"Name": "m", "Entity": "Sessions", "Type": 0}],
                    [_column_select("Funnel Steps", "Step", "f"), _measure_select("Sessions", "Funnel Sessions")],
                    "Closed funnel: sessions that passed every earlier step")
    channel = visual("channel", "clusteredBarChart", 650, 150, 610, 330,
                     {"Category": [{"queryRef": "Sessions.channel"}], "Y": [{"queryRef": "Sessions.Revenue per Session"}]},
                     [{"Name": "c", "Entity": "Sessions", "Type": 0}],
                     [_column_select("Sessions", "channel", "c"), _measure_select("Sessions", "Revenue per Session", "c")],
                     "Revenue per session by first-touch channel")
    trend = visual("trend", "lineChart", 20, 500, 900, 200,
                   {"Category": [{"queryRef": "Date.Date"}], "Y": [{"queryRef": "Sessions.Session Count"}]},
                   [{"Name": "d", "Entity": "Date", "Type": 0}, {"Name": "m", "Entity": "Sessions", "Type": 0}],
                   [_column_select("Date", "Date", "d"), _measure_select("Sessions", "Session Count")],
                   "Sessions per day")
    device = visual("device", "slicer", 940, 500, 320, 200, {"Values": [{"queryRef": "Sessions.device"}]},
                    [{"Name": "s", "Entity": "Sessions", "Type": 0}], [_column_select("Sessions", "device", "s")], "Device")
    section = {"name": "ReportSection", "displayName": "Funnel", "displayOption": 1, "width": 1280, "height": 720,
               "config": "{}", "filters": "[]", "visualContainers": cards + [funnel, channel, trend, device]}
    layout = {"config": json.dumps({"version": "5.43", "themeCollection": {"baseTheme": {"name": "CY24SU06", "version": "5.43", "type": 2}},
                                    "activeSectionIndex": 0}),
              "layoutOptimization": 0, "resourcePackages": [], "sections": [section]}
    write(rp / "report.json", json.dumps(layout, indent=2))


def main() -> None:
    root = HERE
    if (root / f"{NAME}.pbip").exists() and not FORCE:
        # Power BI Desktop re-saves the project in its own (PBIR) layout; that saved
        # version is the source of truth. Regenerating would mix two report formats.
        print(f"{NAME}.pbip already exists (saved by Power BI). Use --force to regenerate from scratch.")
        return
    write(root / f"{NAME}.pbip", json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
                                             "settings": {"enableAutoRecovery": True}}, indent=2))
    semantic_model(root)
    report(root)
    write(root / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    print(f"wrote {root / (NAME + '.pbip')} (data folder: {DATA})")


if __name__ == "__main__":
    main()
