"""Calculate the filament material cost of a 3D print.

Usage:
    python filament.py <weight_grams> <price_per_kg> [print_hours]
    python filament.py --history

Each calculation is logged to history.csv; --history shows the last 10.

Example:
    python filament.py 125 22.50 3.5
"""
import argparse
import csv
from datetime import date
from pathlib import Path

HISTORY_FILE = Path(__file__).with_name("history.csv")
HISTORY_FIELDS = ["date", "weight_g", "price_per_kg", "cost_dkk"]
BOLD_UNDERLINE = "\033[1;4m"
RESET = "\033[0m"


def material_cost(weight_g: float, price_per_kg: float) -> float:
    return weight_g / 1000 * price_per_kg


def fmt_amount(value: float, decimals: int = 2) -> str:
    """Format with '.' as thousand separator and ',' as decimal separator; drop all-zero decimals."""
    text = f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if decimals and text.endswith("," + "0" * decimals):
        text = text[: -(decimals + 1)]
    return text


def grams_per_hour(weight_g: float, hours: float) -> float:
    return weight_g / hours


def append_history(weight: float, price: float, cost: float) -> None:
    """Log one print. Raw numbers are stored; formatting is only for display."""
    is_new = not HISTORY_FILE.exists()
    with HISTORY_FILE.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(HISTORY_FIELDS)
        writer.writerow([date.today().strftime("%d.%m.%Y"), weight, price, round(cost, 2)])


def read_last(n: int = 10) -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    with HISTORY_FILE.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))[-n:]


def show_history(rows: list[dict]) -> None:
    """Print rows as an aligned table with a bold+underlined header and a Total line."""
    headers = ["Date", "Weight g", "Price DKK/kg", "Cost DKK"]
    body = [
        [r["date"], fmt_amount(float(r["weight_g"])), fmt_amount(float(r["price_per_kg"])), fmt_amount(float(r["cost_dkk"]))]
        for r in rows
    ]
    total_weight = sum(float(r["weight_g"]) for r in rows)
    total_cost = sum(float(r["cost_dkk"]) for r in rows)
    total = ["Total", fmt_amount(total_weight), "", fmt_amount(total_cost)]
    widths = [max(len(line[i]) for line in [headers, *body, total]) for i in range(4)]

    def line(cells: list[str], style: str = "") -> str:
        parts = [cells[0].ljust(widths[0])] + [c.rjust(w) for c, w in zip(cells[1:], widths[1:])]
        return "  ".join(f"{style}{p}{RESET if style else ''}" for p in parts)

    print(line(headers, BOLD_UNDERLINE))
    for b in body:
        print(line(b))
    print(line(total))


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the material cost of a 3D print.")
    parser.add_argument("weight", type=float, nargs="?", help="print weight in grams")
    parser.add_argument("price", type=float, nargs="?", help="spool price per kilo")
    parser.add_argument("hours", type=float, nargs="?", help="print time in hours (optional, adds g/h)")
    parser.add_argument("--history", action="store_true", help="show the last 10 prints and exit")
    args = parser.parse_args()

    if args.history:
        rows = read_last(10)
        if not rows:
            parser.exit(0, "No history yet.\n")
        show_history(rows)
        return
    if args.weight is None or args.price is None:
        parser.error("weight and price are required (or use --history)")
    if args.weight < 0 or args.price < 0:
        parser.error("weight and price must not be negative")
    if args.hours is not None and args.hours <= 0:
        parser.error("hours must be greater than zero")

    cost = material_cost(args.weight, args.price)
    append_history(args.weight, args.price, cost)
    print(f"Weight:  {fmt_amount(args.weight)} g")
    print(f"Price:   {fmt_amount(args.price)} DKK per kg")
    print(f"Material cost: {fmt_amount(cost)} DKK")
    if args.hours is not None:
        print(f"Print time: {fmt_amount(args.hours)} h")
        print(f"Throughput: {fmt_amount(grams_per_hour(args.weight, args.hours))} g/h")


if __name__ == "__main__":
    main()
