#!/usr/bin/env python3
import argparse
import csv
import sys


def parse_rows(reader):
    rows = []
    for row in reader:
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) < 2:
            continue
        label = row[0].strip()
        try:
            value = float(row[1])
        except ValueError:
            # Header row or invalid value.
            continue
        rows.append((label, value))
    return rows


def svg_escape(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def main():
    parser = argparse.ArgumentParser(description="Render a simple SVG bar chart from CSV.")
    parser.add_argument("--input", help="CSV file with columns: label,value. Reads stdin if omitted.")
    parser.add_argument("--output", default="chart.svg", help="Output SVG path.")
    parser.add_argument("--title", default="Startup Breakdown", help="Chart title.")
    parser.add_argument("--width", type=int, default=900, help="SVG width in px.")
    parser.add_argument("--row-height", type=int, default=28, help="Row height in px.")
    parser.add_argument("--left-margin", type=int, default=260, help="Left margin for labels.")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            rows = parse_rows(csv.reader(f))
    else:
        rows = parse_rows(csv.reader(sys.stdin))

    if not rows:
        print("No rows parsed. Expected CSV: label,value", file=sys.stderr)
        return 2

    max_value = max(v for _, v in rows)
    bar_area_width = max(100, args.width - args.left_margin - 40)
    height = args.row_height * (len(rows) + 2)

    lines = []
    lines.append(f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{args.width}\" height=\"{height}\">")
    lines.append("<style>text{font-family:Arial, sans-serif;font-size:12px;}</style>")
    lines.append(f"<text x=\"10\" y=\"20\" font-size=\"16\">{svg_escape(args.title)}</text>")

    y = args.row_height * 2
    for label, value in rows:
        bar_width = 0 if max_value == 0 else (value / max_value) * bar_area_width
        lines.append(f"<text x=\"10\" y=\"{y}\">{svg_escape(label)}</text>")
        lines.append(
            f"<rect x=\"{args.left_margin}\" y=\"{y - 12}\" width=\"{bar_width:.1f}\" height=\"14\" fill=\"#4E79A7\"/>"
        )
        lines.append(
            f"<text x=\"{args.left_margin + bar_width + 6:.1f}\" y=\"{y}\">{value:.2f} ms</text>"
        )
        y += args.row_height

    lines.append("</svg>")
    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
