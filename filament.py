"""Calculate the filament material cost of a 3D print.

Usage:
    python filament.py <weight_grams> <price_per_kg> [print_hours]

Example:
    python filament.py 125 22.50 3.5
"""
import argparse


def material_cost(weight_g: float, price_per_kg: float) -> float:
    return weight_g / 1000 * price_per_kg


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
    print(f"Weight:  {args.weight:g} g")
    print(f"Price:   {args.price:.2f} per kg")
    print(f"Material cost: {cost:.2f}")
    if args.hours is not None:
        print(f"Print time: {args.hours:g} h")
        print(f"Throughput: {grams_per_hour(args.weight, args.hours):.2f} g/h")


if __name__ == "__main__":
    main()
