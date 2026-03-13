#!/usr/bin/env python3
import argparse
import csv
import sys


def parse_rows(reader):
    rows = []
    for row in reader:
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) < 3:
            continue
        label = row[0].strip()
        try:
            start_ms = float(row[1])
            dur_ms = float(row[2])
        except ValueError:
            # Header row or invalid value.
            continue
        rows.append((label, start_ms, dur_ms))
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
    parser = argparse.ArgumentParser(description="Render a simple SVG timeline from CSV.")
    parser.add_argument("--input", help="CSV file: label,start_ms,dur_ms. Reads stdin if omitted.")
    parser.add_argument("--output", default="timeline.svg", help="Output SVG path.")
    parser.add_argument("--title", default="Startup Timeline", help="Chart title.")
    parser.add_argument("--width", type=int, default=1000, help="SVG width in px.")
    parser.add_argument("--row-height", type=int, default=24, help="Row height in px.")
    parser.add_argument("--left-margin", type=int, default=260, help="Left margin for labels.")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            rows = parse_rows(csv.reader(f))
    else:
        rows = parse_rows(csv.reader(sys.stdin))

    if not rows:
        print("No rows parsed. Expected CSV: label,start_ms,dur_ms", file=sys.stderr)
        return 2

    min_start = min(s for _, s, _ in rows)
    max_end = max(s + d for _, s, d in rows)
    span = max(1.0, max_end - min_start)

    timeline_width = max(100, args.width - args.left_margin - 40)
    height = args.row_height * (len(rows) + 2)

    lines = []
    lines.append(f"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"{args.width}\" height=\"{height}\">")
    lines.append("<style>text{font-family:Arial, sans-serif;font-size:12px;}</style>")
    lines.append(f"<text x=\"10\" y=\"20\" font-size=\"16\">{svg_escape(args.title)}</text>")

    y = args.row_height * 2
    for label, start_ms, dur_ms in rows:
        x = args.left_margin + ((start_ms - min_start) / span) * timeline_width
        w = (dur_ms / span) * timeline_width
        lines.append(f"<text x=\"10\" y=\"{y}\">{svg_escape(label)}</text>")
        lines.append(
            f"<rect x=\"{x:.1f}\" y=\"{y - 12}\" width=\"{max(1.0, w):.1f}\" height=\"14\" fill=\"#59A14F\"/>"
        )
        lines.append(
            f"<text x=\"{x + w + 6:.1f}\" y=\"{y}\">{dur_ms:.2f} ms</text>"
        )
        y += args.row_height

    lines.append("</svg>")
    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
