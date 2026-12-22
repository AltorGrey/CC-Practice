"""Calculate the filament material cost of a 3D print.

Usage:
    python filament.py <weight_grams> <price_per_kg>

Example:
    python filament.py 125 22.50
"""
import argparse


def material_cost(weight_g: float, price_per_kg: float) -> float:
    return weight_g / 1000 * price_per_kg


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the material cost of a 3D print.")
    parser.add_argument("weight", type=float, help="print weight in grams")
    parser.add_argument("price", type=float, help="spool price per kilo")
    args = parser.parse_args()

    if args.weight < 0 or args.price < 0:
        parser.error("weight and price must not be negative")

    cost = material_cost(args.weight, args.price)
    print(f"Weight:  {args.weight:g} g")
    print(f"Price:   {args.price:.2f} per kg")
    print(f"Material cost: {cost:.2f}")


if __name__ == "__main__":
    main()
