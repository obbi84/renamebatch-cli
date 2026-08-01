'''Planning and applying numbered batch renames.'''

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

NUMBER_WIDTH = 3


@dataclass(frozen=True)
class RenamePlan:
    '''One source-to-target rename.'''

    source: Path
    target: Path
    number: int


@dataclass(frozen=True)
class BatchOptions:
    '''User-selected options for a rename batch.'''

    directory: Path
    prefix: str = 'file-'
    start: int = 1
    dry_run: bool = True
    overwrite: bool = False
    recursive: bool = False

    def __post_init__(self) -> None:
        if not self.directory.exists():
            raise ValueError(f'directory does not exist: {self.directory}')
        if not self.directory.is_dir():
            raise ValueError(f'not a directory: {self.directory}')
        if self.start < 0:
            raise ValueError('start must be zero or greater')
        if '/' in self.prefix:
            raise ValueError('prefix must not contain path separators')


def iter_files(directory: Path, recursive: bool = False) -> list[Path]:
    '''Return regular files in deterministic name order.'''

    if recursive:
        candidates = (path for path in directory.rglob('*') if path.is_file())
    else:
        candidates = (path for path in directory.iterdir() if path.is_file())
    return sorted(candidates, key=lambda path: path.as_posix())


def target_for(path: Path, prefix: str, number: int) -> Path:
    '''Build a target path while preserving the original suffix.'''

    return path.with_name(f'{prefix}{number:0{NUMBER_WIDTH}d}{path.suffix}')


def build_plan(options: BatchOptions) -> list[RenamePlan]:
    '''Create a rename plan without modifying the filesystem.'''

    plans: list[RenamePlan] = []
    for offset, path in enumerate(iter_files(options.directory, options.recursive)):
        number = options.start + offset
        target = target_for(path, options.prefix, number)
        plans.append(RenamePlan(source=path, target=target, number=number))
    return plans


def validate_plan(plans: Sequence[RenamePlan], overwrite: bool = False) -> list[str]:
    '''Return human-readable problems that would prevent a safe rename.'''

    errors: list[str] = []
    targets: dict[Path, Path] = {}
    for plan in plans:
        if plan.target in targets:
            first = targets[plan.target]
            errors.append(f'duplicate target: {plan.target} (from {first} and {plan.source})')
            continue
        targets[plan.target] = plan.source
        if plan.target.exists() and plan.target != plan.source and not overwrite:
            errors.append(f'target exists: {plan.target}')
    return errors


def apply_plan(plans: Sequence[RenamePlan]) -> None:
    '''Apply a validated rename plan.'''

    for plan in plans:
        if plan.source == plan.target:
            continue
        plan.source.rename(plan.target)


def format_plan(plans: Sequence[RenamePlan], dry_run: bool = True) -> str:
    '''Render a plan for the terminal.'''

    lines: list[str] = []
    verb = 'Would rename' if dry_run else 'Renamed'
    for plan in plans:
        lines.append(f'{verb} {plan.source} -> {plan.target}')
    if dry_run:
        lines.append(f'Dry run: {len(plans)} file(s)')
    else:
        lines.append(f'Applied {len(plans)} file(s)')
    return '\n'.join(lines)
