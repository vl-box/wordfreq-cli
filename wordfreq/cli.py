"""Command line entry point for wordfreq."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .counter import count_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='wordfreq',
        description='Count words across text files and print the most common ones.',
    )
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    parser.add_argument('paths', nargs='+', metavar='PATH', help='files or glob patterns')
    parser.add_argument('--top', type=int, default=20, help='rows to print (default: 20)')
    parser.add_argument('--min-length', type=int, default=1, help='drop tokens shorter than this')
    parser.add_argument('--min-count', type=int, default=1, help='drop words seen fewer times')
    parser.add_argument('--case-sensitive', action='store_true', help='keep original casing')
    parser.add_argument('--json', action='store_true', help='emit JSON instead of a table')
    return parser


def validate(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.top < 1:
        parser.error('--top must be at least 1')
    if args.min_length < 1:
        parser.error('--min-length must be at least 1')
    if args.min_count < 1:
        parser.error('--min-count must be at least 1')


def format_table(rows, total: int) -> str:
    width = max((len(word) for word, _ in rows), default=4)
    header = f"{'word':<{width}}  {'count':>5}  {'share':>6}"
    lines = [header]
    for word, count in rows:
        share = count / total if total else 0.0
        lines.append(f"{word:<{width}}  {count:>5}  {share:6.2%}")
    return '\n'.join(lines)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    validate(parser, args)
    counts, read, skipped = count_files(
        args.paths, min_length=args.min_length, case_sensitive=args.case_sensitive
    )
    for path, reason in skipped:
        print(f'wordfreq: skipped {path}: {reason}', file=sys.stderr)
    if read == 0:
        print('wordfreq: no readable input files', file=sys.stderr)
        return 2
    rows = counts.ranked(limit=args.top, min_count=args.min_count)
    total = sum(counts.totals.values())
    if args.json:
        payload = {
            'files': read,
            'tokens': total,
            'words': len(counts),
            'top': [{'word': word, 'count': count} for word, count in rows],
        }
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(format_table(rows, total))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
