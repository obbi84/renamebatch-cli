'''Command-line entry point for renamebatch.'''

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .model import BatchOptions, apply_plan, build_plan, format_plan, validate_plan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='renamebatch',
        description='Rename files with a numbered prefix.',
    )
    parser.add_argument('directory', type=Path, help='directory containing files to rename')
    parser.add_argument('--prefix', default='file-', help='text before the number (default: file-)')
    parser.add_argument('--start', type=int, default=1, help='first number in the batch (default: 1)')
    parser.add_argument('--apply', action='store_true', help='perform the renames instead of previewing')
    parser.add_argument('--overwrite', action='store_true', help='allow replacement of existing targets')
    parser.add_argument('--recursive', action='store_true', help='include files in subdirectories')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        options = BatchOptions(
            directory=args.directory,
            prefix=args.prefix,
            start=args.start,
            dry_run=not args.apply,
            overwrite=args.overwrite,
            recursive=args.recursive,
        )
        plans = build_plan(options)
        errors = validate_plan(plans, options.overwrite)
    except ValueError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(f'error: {error}', file=sys.stderr)
        return 1
    print(format_plan(plans, dry_run=options.dry_run))
    if not options.dry_run:
        apply_plan(plans)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
