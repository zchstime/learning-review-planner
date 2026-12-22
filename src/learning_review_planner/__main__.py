import argparse
import csv
import math
from datetime import date, timedelta
from pathlib import Path

def schedule(interval,ease,quality):
 if quality<3:return 1,max(1.3,ease-.2)
 new_ease=max(1.3,ease+(0.1-(5-quality)*(0.08+(5-quality)*0.02)))
 return max(1,round(interval*new_ease)),round(new_ease,2)
def load(path):
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            last = date.fromisoformat(row["last_review"])
            interval = int(row.get("interval") or 1)
            rows.append({**row, "last_review": last, "interval": interval,
                         "ease": float(row.get("ease") or 2.5),
                         "due": last + timedelta(days=interval)})
    return rows
def due(rows,today): return sorted((x for x in rows if x["due"]<=today),key=lambda x:(x["due"],x["item"]))
def markdown(rows,today):
 items=due(rows,today); return "# Learning Review Plan\n\n"+f"Date: **{today}** · due cards: **{len(items)}**\n\n"+("\n".join(f"- **{x['item']}** — due {x['due']} · interval {x['interval']}d · ease {x['ease']}" for x in items) or "✅ Nothing due.")+"\n"


def export_review(source, output, item, quality, today):
    with Path(source).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        fields = reader.fieldnames or []
        if not {"item", "last_review"} <= set(fields):
            raise ValueError("CSV needs item and last_review columns")
        if len(set(fields)) != len(fields):
            raise ValueError("CSV column names must be unique")
        rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError("CSV rows must match the header")

    matches = [row for row in rows if row["item"] == item]
    if not matches:
        raise ValueError(f"no item named {item!r}")
    if len(matches) > 1:
        raise ValueError(f"multiple rows match the item {item!r}")
    row = matches[0]
    if today < date.fromisoformat(row["last_review"]):
        raise ValueError("review date is before its last review")
    interval = int(row.get("interval") or 1)
    ease = float(row.get("ease") or 2.5)
    if interval < 1 or not math.isfinite(ease) or ease <= 0:
        raise ValueError("the item needs a positive interval and finite positive ease")
    interval, ease = schedule(interval, ease, quality)
    if interval > (date.max - today).days:
        raise ValueError("the next review date is outside the calendar range")
    row.update(last_review=today.isoformat(), interval=str(interval),
               ease=str(ease), quality=str(quality))

    fields = fields + [field for field in ("interval", "ease", "quality") if field not in fields]
    # Exclusive creation protects the input and any existing export.
    with Path(output).open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Plan transparent spaced reviews from CSV")
    parser.add_argument("csv")
    parser.add_argument("--date", help="Report or review date (default: today)")
    parser.add_argument("--output", help="Report path, or a new CSV with --review")
    parser.add_argument("--review", metavar="ITEM", help="Record a review for this exact item")
    parser.add_argument("--quality", type=int, choices=range(6), help="Review rating from 0 to 5")
    args = parser.parse_args(argv)
    if args.review is not None and (args.quality is None or args.output is None):
        parser.error("--review requires --quality and --output")
    if args.review is None and args.quality is not None:
        parser.error("--quality requires --review")
    try:
        today = date.fromisoformat(args.date) if args.date else date.today()
        if args.review is not None:
            export_review(args.csv, args.output, args.review, args.quality, today)
            return
        text = markdown(load(args.csv), today)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            print(text)
    except FileExistsError:
        parser.error(f"output already exists: {args.output}")
    except (OSError, ValueError, OverflowError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
