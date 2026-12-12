"""Contrôles qualité et suivi ADV sur des commandes entièrement fictives."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ["order_id","customer_id","region","ordered_on","promised_on","delivered_on","status","amount_eur"]
REGIONS = {"Nord","Sud","Est","Ouest"}
STATUS = {"open","delivered","cancelled"}


def read_date(value):
    return date.fromisoformat(value)


def validate(rows, as_of):
    good, issues, seen = [], [], set()
    for line, row in enumerate(rows, 2):
        bad = []
        order = row["order_id"]
        if not order or not row["customer_id"]: bad.append("missing_id")
        if order in seen: bad.append("duplicate_order_id")
        if row["region"] not in REGIONS: bad.append("invalid_region")
        if row["status"] not in STATUS: bad.append("invalid_status")
        try:
            ordered = read_date(row["ordered_on"])
            promised = read_date(row["promised_on"])
            delivered = read_date(row["delivered_on"]) if row["delivered_on"] else None
            if promised < ordered or ordered > as_of or (delivered and not ordered <= delivered <= as_of):
                bad.append("inconsistent_dates")
        except ValueError:
            bad.append("invalid_date")
        if (row["status"] == "delivered") != bool(row["delivered_on"]):
            bad.append("inconsistent_delivery_status")
        try:
            amount = Decimal(row["amount_eur"])
            if not amount.is_finite() or amount < 0: bad.append("invalid_amount")
        except InvalidOperation:
            bad.append("invalid_amount")
        if bad:
            issues.extend({"source_line":line,"order_id":order,"issue":x} for x in bad)
            continue
        seen.add(order)
        good.append({**row,"amount_eur":str(amount.normalize().quantize(Decimal("0.01"))),
                     "late_delivery":int(bool(delivered and delivered > promised)),
                     "overdue_open":int(row["status"]=="open" and promised < as_of)})
    return good, issues


def kpis(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["ordered_on"][:7], row["region"])].append(row)
    result = []
    for (month, region), group in sorted(groups.items()):
        status = Counter(r["status"] for r in group)
        delivered = status["delivered"]
        late = sum(r["late_delivery"] for r in group)
        amount = sum((Decimal(r["amount_eur"]) for r in group if r["status"] == "delivered"), Decimal("0"))
        result.append(dict(month=month, region=region, orders=len(group), delivered=delivered,
                           open_orders=status["open"], cancelled=status["cancelled"],
                           overdue_open=sum(r["overdue_open"] for r in group),
                           on_time_deliveries=delivered-late,
                           on_time_rate=f"{(delivered-late)/delivered:.4f}" if delivered else "",
                           delivered_amount_eur=f"{amount:.2f}"))
    return result


def write_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer=csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def run(source, out, as_of):
    with source.open(newline="", encoding="utf-8-sig") as file:
        reader=csv.DictReader(file)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"Colonnes attendues : {', '.join(FIELDS)}")
        rows=[{k:(r[k] or "").strip() for k in FIELDS} for r in reader]
    valid, issues=validate(rows, as_of)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out/"orders_clean.csv", FIELDS+["late_delivery","overdue_open"], valid)
    write_csv(out/"quality_issues.csv", ["source_line","order_id","issue"], issues)
    write_csv(out/"kpis_month_region.csv", ["month","region","orders","delivered","open_orders","cancelled",
                                           "overdue_open","on_time_deliveries","on_time_rate","delivered_amount_eur"], kpis(valid))
    rejected=len({i["source_line"] for i in issues})
    print(f"{len(rows)} lues, {len(valid)} valides, {rejected} rejetées, {len(issues)} anomalies")
    return len(valid), rejected


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=Path(__file__).with_name("crm_orders_demo.csv"))
    parser.add_argument("--out",type=Path,default=Path("output"))
    parser.add_argument("--as-of",type=read_date,default=date(2026,12,12))
    args=parser.parse_args()
    run(args.source,args.out,args.as_of)


if __name__=="__main__":
    main()
