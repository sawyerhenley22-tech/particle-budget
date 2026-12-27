"""Estimate particle counts from exported Roblox XML. No network or dependencies."""
import argparse
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def number(value):
    n = float(value)
    if not 0 <= n <= 1e9:
        raise ValueError("invalid particle property")
    return n


def inspect(path):
    with open(path, "rb") as source:
        raw = source.read(32 * 1024 * 1024 + 1)
    if len(raw) > 32 * 1024 * 1024:
        raise ValueError("file exceeds 32 MiB")
    xml = raw.decode("utf-8-sig")
    if "<!DOCTYPE" in xml or chr(0) in xml:
        raise ValueError("expected UTF-8 Roblox XML without DTDs")
    root = ET.fromstring(xml)
    if root.tag != "roblox":
        raise ValueError("expected Roblox XML")
    rows = []

    def visit(item, parent):
        props = {p.get("name"): (p.text or "").strip()
                 for p in item.findall("./Properties/*")}
        kind = item.get("class", "Item")
        name = parent + "/" + props.get("Name", kind)
        if kind == "ParticleEmitter":
            try:
                lo, hi = map(number, props["Lifetime"].split())
                rate = number(props["Rate"])
                enabled = props["Enabled"].lower()
                if lo > hi or enabled not in ("true", "false"):
                    raise ValueError("invalid Lifetime or Enabled")
            except (KeyError, ValueError) as error:
                raise ValueError(f"{name} missing or invalid property {error}") from error
            if enabled == "false":
                rate = 0
            rows.append(dict(path=name, enabled=enabled == "true", rate=rate,
                             average=rate * (lo + hi) / 2, long_life=rate * hi))
        for child in item.findall("Item"):
            visit(child, name)

    for item in root.findall("Item"):
        visit(item, "")
    rows.sort(key=lambda row: -row["long_life"])
    return dict(file=str(path), emitters=rows,
                average=math.fsum(row["average"] for row in rows),
                long_life=math.fsum(row["long_life"] for row in rows))


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--limit", type=number, help="maximum long-life estimate per file")
    parser.add_argument("--json", action="store_true")
    opts = parser.parse_args(args)
    try:
        results = [inspect(path) for path in opts.files]
    except (OSError, ValueError, ET.ParseError, RecursionError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    if opts.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print(f"{r['file']}   average {r['average']:.1f}   long life {r['long_life']:.1f}")
            for row in r["emitters"]:
                label = "" if row["enabled"] else " (disabled)"
                print(f"  {row['long_life']:8.1f}  {ascii(row['path'])}{label}")
    return int(opts.limit is not None and any(r["long_life"] > opts.limit for r in results))


if __name__ == "__main__":
    sys.exit(main())

