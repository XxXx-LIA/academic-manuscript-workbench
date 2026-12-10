#!/usr/bin/env python3
"""Calculate manuscript columns, artwork grids, and final-size artwork properties."""

import argparse
from decimal import Decimal, InvalidOperation, ROUND_CEILING
import json


def dimension(text, *, nonnegative=False):
    """Parse a finite positive decimal, or a nonnegative margin or gap."""
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("enter a finite decimal number") from exc
    if not value.is_finite() or (value < 0 if nonnegative else value <= 0):
        raise argparse.ArgumentTypeError("enter a nonnegative number" if nonnegative else "enter a positive number")
    return value


def optional_space(text):
    return dimension(text, nonnegative=True)


def count(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("enter an integer of at least 1")
    return value


def calculate_columns(args):
    content = args.page - args.left - args.right
    column = (content - (args.count - 1) * args.gap) / args.count
    if column <= 0:
        raise ValueError("page width must exceed margins and column gaps")
    return {"content_width_mm": float(content), "column_width_mm": float(column), "columns": args.count}


def calculate_grid(args):
    width = (args.width - 2 * args.outer_x - (args.cols - 1) * args.gap_x) / args.cols
    height = (args.height - 2 * args.outer_y - (args.rows - 1) * args.gap_y) / args.rows
    if width <= 0 or height <= 0:
        raise ValueError("figure width and height must exceed the corresponding padding and panel gaps")
    return {"panel_width_mm": float(width), "panel_height_mm": float(height), "cols": args.cols, "rows": args.rows}


def calculate_artwork(args):
    scale = args.placed_width / args.source_width
    placed_height = args.height * scale if args.height is not None else None
    result = {
        "scale": float(scale),
        "placed_width_mm": float(args.placed_width),
        "placed_height_mm": float(placed_height) if placed_height is not None else None,
        "placed_font_pt": round(float(args.font * scale), 4) if args.font is not None else None,
        "placed_line_pt": round(float(args.line * scale), 4) if args.line is not None else None,
    }
    if args.dpi is not None:
        denominator = Decimal("25.4")
        result["minimum_width_px"] = int((args.placed_width * args.dpi / denominator).to_integral_value(rounding=ROUND_CEILING))
        if placed_height is not None:
            result["minimum_height_px"] = int((placed_height * args.dpi / denominator).to_integral_value(rounding=ROUND_CEILING))
    if args.width_px is not None:
        result["effective_horizontal_dpi"] = round(float(args.width_px * Decimal("25.4") / args.placed_width), 3)
    if args.height_px is not None:
        if placed_height is None:
            raise ValueError("--height-px also requires --height, measured at source width")
        result["effective_vertical_dpi"] = round(float(args.height_px * Decimal("25.4") / placed_height), 3)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)

    columns = cmds.add_parser("columns", help="Calculate equal columns from page, margins and gutters")
    columns.add_argument("--page", type=dimension, required=True, help="Page width in mm")
    columns.add_argument("--left", type=optional_space, default=Decimal(0), help="Left margin in mm")
    columns.add_argument("--right", type=optional_space, default=Decimal(0), help="Right margin in mm")
    columns.add_argument("--gap", type=optional_space, default=Decimal(0), help="Gap between columns in mm")
    columns.add_argument("--count", type=count, default=2, help="Number of equal columns")
    columns.set_defaults(handler=calculate_columns)

    grid = cmds.add_parser("grid", help="Calculate equal panel bounds, including labels and legends")
    grid.add_argument("--width", type=dimension, required=True, help="Final figure width in mm")
    grid.add_argument("--height", type=dimension, required=True, help="Final figure height in mm")
    grid.add_argument("--cols", type=count, default=2)
    grid.add_argument("--rows", type=count, default=2)
    grid.add_argument("--gap-x", type=optional_space, default=Decimal(0), help="Horizontal panel gap in mm")
    grid.add_argument("--gap-y", type=optional_space, default=Decimal(0), help="Vertical panel gap in mm")
    grid.add_argument("--outer-x", type=optional_space, default=Decimal(0), help="Padding on each horizontal edge in mm")
    grid.add_argument("--outer-y", type=optional_space, default=Decimal(0), help="Padding on each vertical edge in mm")
    grid.set_defaults(handler=calculate_grid)

    artwork = cmds.add_parser("artwork", help="Calculate placement, scaled type, and resolution")
    artwork.add_argument("--source-width", type=dimension, required=True, help="Source width in mm")
    artwork.add_argument("--placed-width", type=dimension, required=True, help="Placed width in mm")
    artwork.add_argument("--height", type=dimension, help="Source height in mm")
    artwork.add_argument("--font", type=dimension, help="Source font size in pt")
    artwork.add_argument("--line", type=dimension, help="Source stroke width in pt")
    artwork.add_argument("--dpi", type=dimension, help="Target bitmap dpi at placement size")
    artwork.add_argument("--width-px", type=count, help="Actual bitmap width in pixels")
    artwork.add_argument("--height-px", type=count, help="Actual bitmap height in pixels")
    artwork.set_defaults(handler=calculate_artwork)

    args = parser.parse_args()
    try:
        result = args.handler(args)
    except (ValueError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
