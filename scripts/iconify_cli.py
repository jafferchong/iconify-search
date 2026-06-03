#!/usr/bin/env python
"""Iconify CLI — search, get, save SVG icons."""

import sys
import os
import argparse
from iconify_client import IconifyClient


def cmd_search(args):
    client = IconifyClient()
    results = client.search(args.query, limit=args.limit, prefix=args.prefix)
    if not results:
        print("No results.")
        return
    print(f"{len(results)} results for '{args.query}':\n")
    for i, r in enumerate(results):
        print(f"  {i+1:3d}. {r['full_name']:40s} [{r['collection_name']}]")


def cmd_collections(args):
    client = IconifyClient()
    cols = client.list_collections()
    if args.filter:
        cols = [c for c in cols if args.filter.lower() in c["prefix"].lower()
                or args.filter.lower() in c["name"].lower()]
    print(f"{len(cols)} collections:\n")
    for c in cols:
        print(f"  {c['prefix']:25s} {c['name']:40s} {c['total']:>6d} icons"
              f"  [{c.get('license','?')}]")


def cmd_get(args):
    client = IconifyClient()
    svg = client.fetch_svg(args.name, color=args.color,
                           width=args.size, height=args.size)
    if not svg:
        print(f"Icon not found: {args.name}", file=sys.stderr)
        sys.exit(1)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"Saved: {args.output} ({len(svg)} chars)")
    else:
        print(svg)


def cmd_save(args):
    client = IconifyClient()
    ok = client.save_svg(args.name, args.output, color=args.color,
                         width=args.size, height=args.size)
    if ok:
        size = os.path.getsize(args.output)
        print(f"Saved: {args.output} ({size} bytes)")
    else:
        print(f"Icon not found: {args.name}", file=sys.stderr)
        sys.exit(1)


def cmd_batch(args):
    client = IconifyClient()
    icons = [n.strip() for n in args.names.split(",")]
    results = client.save_batch(icons, args.dir, color=args.color,
                                 width=args.size, height=args.size)
    ok = sum(1 for v in results.values() if v)
    print(f"Batch: {ok}/{len(icons)} saved to {args.dir}")


def cmd_cache(args):
    client = IconifyClient()
    if args.clear:
        n = client.cache_clear()
        print(f"Cleared {n} cached icons.")
    else:
        s = client.cache_stats()
        print(f"Cache: {s['count']} icons, {s['size_kb']} KB")
        print(f"Dir: {s['dir']}")


def main():
    p = argparse.ArgumentParser(prog="iconify", description="Iconify Icon CLI")
    sub = p.add_subparsers(dest="cmd")

    # search
    sp = sub.add_parser("search", help="Search icons by keyword")
    sp.add_argument("query")
    sp.add_argument("--limit", type=int, default=30)
    sp.add_argument("--prefix", help="Filter by collection prefix")
    sp.set_defaults(func=cmd_search)

    # collections
    cp = sub.add_parser("collections", help="List icon collections")
    cp.add_argument("--filter", help="Filter by prefix/name")
    cp.set_defaults(func=cmd_collections)

    # get
    gp = sub.add_parser("get", help="Get SVG to stdout")
    gp.add_argument("name", help="Icon name (e.g. lucide:home)")
    gp.add_argument("-o", "--output", help="Save to file")
    gp.add_argument("--color", help="Hex color (e.g. #FF6600)")
    gp.add_argument("--size", type=int, help="Width/height in px")
    gp.set_defaults(func=cmd_get)

    # save
    sv = sub.add_parser("save", help="Save SVG to file")
    sv.add_argument("name")
    sv.add_argument("-o", "--output", required=True)
    sv.add_argument("--color")
    sv.add_argument("--size", type=int)
    sv.set_defaults(func=cmd_save)

    # batch
    bp = sub.add_parser("batch", help="Batch export icons")
    bp.add_argument("names", help="Comma-separated icon names")
    bp.add_argument("-d", "--dir", required=True, help="Output directory")
    bp.add_argument("--color")
    bp.add_argument("--size", type=int)
    bp.set_defaults(func=cmd_batch)

    # cache
    ch = sub.add_parser("cache", help="Manage icon cache")
    ch.add_argument("--clear", action="store_true")
    ch.set_defaults(func=cmd_cache)

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
