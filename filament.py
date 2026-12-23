"""Calculate the filament material cost of a 3D print.

Usage:
    python filament.py <weight_grams> <price_per_kg> [print_hours]

Example:
    python filament.py 125 22.50 3.5
"""
import argparse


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


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the material cost of a 3D print.")
    parser.add_argument("weight", type=float, help="print weight in grams")
    parser.add_argument("price", type=float, help="spool price per kilo")
    parser.add_argument("hours", type=float, nargs="?", help="print time in hours (optional, adds g/h)")
    args = parser.parse_args()

    if args.weight < 0 or args.price < 0:
        parser.error("weight and price must not be negative")
    if args.hours is not None and args.hours <= 0:
        parser.error("hours must be greater than zero")

    cost = material_cost(args.weight, args.price)
    print(f"Weight:  {fmt_amount(args.weight)} g")
    print(f"Price:   {fmt_amount(args.price)} DKK per kg")
    print(f"Material cost: {fmt_amount(cost)} DKK")
    if args.hours is not None:
        print(f"Print time: {fmt_amount(args.hours)} h")
        print(f"Throughput: {fmt_amount(grams_per_hour(args.weight, args.hours))} g/h")


if __name__ == "__main__":
    main()
