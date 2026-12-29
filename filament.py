"""Calculate the filament material cost of a 3D print.

Usage:
    python filament.py <weight_grams> <price_per_kg> [print_hours]
    python filament.py --history
    python filament.py --export

Each calculation is logged to history.csv; --history shows the last 10 and
--export writes them to history.xlsx (needs openpyxl).

Example:
    python filament.py 125 22.50 3.5
"""
import argparse
import csv
from datetime import date
from pathlib import Path

HISTORY_FILE = Path(__file__).with_name("history.csv")
EXPORT_FILE = Path(__file__).with_name("history.xlsx")
HISTORY_FIELDS =["date", "weight_g", "price_per_kg", "cost_dkk"]
BOLD_UNDERLINE = "\033[1;4m"
RESET = "\033[0m"
# Alternating row colors: black text on near-white / light blue, so rows stay readable on any terminal theme.
ROW_STYLES = ["\033[30;48;5;255m", "\033[30;48;5;153m"]
EXCEL_ROW_FILLS = ["FFFFFF", "DDEBF7"]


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

    def line(cells: list[str], style: str = "", band: bool = False) -> str:
        parts = [cells[0].ljust(widths[0])] + [c.rjust(w) for c, w in zip(cells[1:], widths[1:])]
        if band:  # one unbroken colored stripe across the whole row
            return f"{style}{'  '.join(parts)}{RESET}"
        return "  ".join(f"{style}{p}{RESET if style else ''}" for p in parts)

    print(line(headers, BOLD_UNDERLINE))
    for i, b in enumerate(body):
        print(line(b, ROW_STYLES[i % 2], band=True))
    print(line(total))


def export_excel(rows: list[dict], path: Path = EXPORT_FILE) -> None:
    """Write rows to a printable xlsx: bold+underlined headers and a Total row of summed values."""
    from openpyxl import Workbook  # imported here so the rest of the tool works without openpyxl
    from openpyxl.styles import Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "History"
    ws.append(["Date", "Weight g", "Price DKK/kg", "Cost DKK"])
    for r in rows:
        ws.append([r["date"], float(r["weight_g"]), float(r["price_per_kg"]), float(r["cost_dkk"])])

    last = len(rows) + 1
    total_row = last + 1
    ws.cell(total_row, 1, "Total")
    # Plain values, not =SUM() formulas: openpyxl can't calculate, so formulas show
    # empty in viewers that don't recalculate. Price/kg is not summed (meaningless).
    ws.cell(total_row, 2, round(sum(float(r["weight_g"]) for r in rows), 2))
    ws.cell(total_row, 4, round(sum(float(r["cost_dkk"]) for r in rows), 2))

    header_font = Font(bold=True, underline="single")
    for cell in ws[1]:
        cell.font = header_font
    for cell in ws[total_row]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows(min_row=2, max_row=total_row, min_col=2, max_col=4):
        for cell in row:
            cell.number_format = "#,##0.00"
    for i, row in enumerate(ws.iter_rows(min_row=2, max_row=last, max_col=4)):
        fill = PatternFill("solid", fgColor=EXCEL_ROW_FILLS[i % 2])
        for cell in row:
            cell.fill = fill
    for col, width in zip("ABCD", (14, 12, 16, 12)):
        ws.column_dimensions[col].width = width

    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the material cost of a 3D print.")
    parser.add_argument("weight", type=float, nargs="?", help="print weight in grams")
    parser.add_argument("price", type=float, nargs="?", help="spool price per kilo")
    parser.add_argument("hours", type=float, nargs="?", help="print time in hours (optional, adds g/h)")
    parser.add_argument("--history", action="store_true", help="show the last 10 prints and exit")
    parser.add_argument("--export", action="store_true", help="write the last 10 prints to history.xlsx and exit")
    args = parser.parse_args()

    if args.export:
        rows = read_last(10)
        if not rows:
            parser.exit(0, "No history yet.\n")
        try:
            export_excel(rows)
        except ImportError:
            parser.error("--export needs openpyxl: pip install -r requirements.txt")
        except PermissionError:
            parser.error(f"cannot write {EXPORT_FILE.name}: close it in Excel and try again")
        print(f"Exported {len(rows)} prints to {EXPORT_FILE.name}")
        return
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
