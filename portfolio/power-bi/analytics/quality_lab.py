"""Reproducible, explicitly synthetic statement-ingestion stress lab.
Uses Python validation, integer cents, SQLite CTEs, window functions and audit checks.
No private accounts or live bank statements are read.
Usage: python3 portfolio/power-bi/analytics/quality_lab.py
"""
from __future__ import annotations
import csv, sqlite3, random, re, unicodedata, json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from calendar import monthrange
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RNG_SEED = 20261228
ACCOUNTS = ("Everyday checking", "Credit card", "Savings")
MERCHANTS = ("Groceries market", "North transit", "Coffee house", "Book shop", "Pharmacy", "Local restaurant", "Internet service", "Streaming media", "Phone plan", "Home supplies")

def generate():
    rng = random.Random(RNG_SEED)
    rows = []
    for month in range(1, 13):
        batch = f"2026-{month:02d}"
        for a, account in enumerate(ACCOUNTS):
            # 36 batches, variable load, realistic cash-flow types; explicit fictional data.
            n = (36 + (month * 3 + a * 7) % 19) if a < 2 else (12 + (month * 2) % 8)
            valid = []
            for i in range(n):
                d = f"{batch}-{rng.randint(1,monthrange(2026,month)[1]):02d}"
                draw = rng.random()
                if a == 2 or (a == 0 and draw < .12):
                    desc, cents, kind = "Transfer to savings", rng.randint(1000,20000), "Transfer"
                elif a == 0 and draw < .20:
                    desc, cents, kind = "Payroll deposit", 155000, "Income"
                elif a == 0 and draw < .26:
                    desc, cents, kind = "Credit card repayment", -rng.randint(2500,40000), "Card payment"
                elif draw < .31:
                    desc, cents, kind = "Store refund", rng.randint(500,9000), "Refund"
                else:
                    desc, cents, kind = rng.choice(MERCHANTS), -rng.randint(300,18000), "Purchase"
                valid.append(dict(batch_month=batch,batch_account=account,account=account,posted_date=d,description=desc,amount=f"{Decimal(cents)/100:.2f}",currency="CAD",kind=kind))
            rows.extend(valid)
            # Deterministic injected defects; duplicated key deliberately varies case/whitespace.
            for j in range(1+(month+a)%4):
                x=dict(valid[j])
                x["description"]="  "+x["description"].upper()+" "
                rows.append(x)
            for j in range(1+(month*2+a)%3):
                x=dict(valid[-1-j]); which=(month+a+j)%5
                if which==0:x["posted_date"]="2026-02-30"
                elif which==1:x["description"]=" "
                elif which==2:x["amount"]="not-an-amount"
                elif which==3:x["currency"]="USD"
                else:x["account"]="Unmapped account"
                rows.append(x)
    return rows

def validate(r):
    clean=" ".join(unicodedata.normalize("NFKC",r["description"]).casefold().split())
    cents=None; error=None
    try:
        date.fromisoformat(r["posted_date"])
    except ValueError: error="Invalid date"
    if not error and not clean: error="Empty description"
    if not error:
        try:
            amount=Decimal(r["amount"])
            if not amount.is_finite() or amount.quantize(Decimal(".01"))!=amount: raise InvalidOperation
            cents=int(amount*100)
            if cents==0: raise InvalidOperation
        except (InvalidOperation,ValueError,OverflowError): error="Invalid amount"
    if not error and r["currency"]!="CAD": error="Unsupported currency"
    if not error and (r["account"] not in ACCOUNTS or r["account"]!=r["batch_account"]): error="Unmapped account"
    return clean,cents,error

def run():
    rows=generate()
    con=sqlite3.connect(":memory:")
    con.execute("""CREATE TABLE staging (
       row_id INTEGER PRIMARY KEY, batch_month TEXT NOT NULL, batch_account TEXT NOT NULL,
       account TEXT, posted_date TEXT, cleaned_description TEXT, amount_cents INTEGER,
       kind TEXT, validation_error TEXT
    )""")
    con.executemany("INSERT INTO staging VALUES (?,?,?,?,?,?,?,?,?)",[
       (i+1,r["batch_month"],r["batch_account"],r["account"],r["posted_date"],v[0],v[1],r["kind"],v[2])
       for i,r in enumerate(rows) for v in [validate(r)]
    ])
    con.executescript((ROOT/'analytics'/'quality_model.sql').read_text())
    batches=con.execute("SELECT * FROM batch_quality ORDER BY month, account").fetchall()
    exceptions=con.execute("SELECT * FROM exception_detail ORDER BY month, account, reason").fetchall()
    trend=con.execute("SELECT * FROM monthly_acceptance ORDER BY month, account").fetchall()
    # Reconcile all rows and compare Python validation classification against SQL.
    counts=Counter(dict(con.execute("SELECT disposition, COUNT(*) FROM audited GROUP BY disposition")))
    assert sum(counts.values()) == len(rows)
    assert sum(r[2] for r in batches)==len(rows)
    assert all(r[2]==r[3]+r[4]+r[5] for r in batches)
    assert counts["Rejected"]==sum(validate(r)[2] is not None for r in rows)
    assert sum(r[3] for r in exceptions)==counts["Rejected"]+counts["Duplicate candidate"]
    assert len(batches)==36 and len(trend)==36
    assert con.execute("""SELECT COUNT(*) FROM (SELECT account,posted_date,cleaned_description,amount_cents
       FROM audited WHERE disposition='Accepted' GROUP BY 1,2,3,4 HAVING COUNT(*)>1)""").fetchone()[0]==0
    assert all(r[6]>=0 for r in batches)
    return batches,exceptions,trend,{
      "seed":RNG_SEED,"batches":len(batches),"accounts":len(ACCOUNTS),"raw_rows":len(rows),
      "accepted_rows":counts["Accepted"],"duplicate_rows":counts["Duplicate candidate"],"rejected_rows":counts["Rejected"],
      "acceptance_rate":round(counts["Accepted"]/len(rows),6),"synthetic_only":True
    }

def write_csv(path,header,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)

if __name__=="__main__":
    batches,exceptions,trend,summary=run()
    data=ROOT/"data"; data.mkdir(exist_ok=True)
    write_csv(data/"quality_batches.csv",["Month","Account","Raw Rows","Accepted Rows","Duplicate Candidates","Rejected Rows","Accepted Purchase Cents"],batches)
    write_csv(data/"quality_exceptions.csv",["Month","Account","Exception Reason","Exception Rows"],exceptions)
    write_csv(data/"quality_monthly_acceptance.csv",["Month","Account","Raw Rows","Accepted Rows","Acceptance Pct","MoM Change pp"],trend)
    (data/"quality_lab_summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
