# renamebatch-cli

Preview a numbered batch rename before touching files:

```sh
python -m renamebatch.cli photos --prefix trip- --start 1
```

```text
Would rename photos/beach.jpg -> photos/trip-001.jpg
Would rename photos/harbor.jpg -> photos/trip-002.jpg
Dry run: 2 file(s)
```

`renamebatch` lists regular files in a directory, builds a deterministic target name for each file, and only changes names when you pass `--apply`.

## How it works

1. Collects files from the target directory.
2. Sorts them by filename.
3. Assigns `prefix + three-digit number + original suffix`.
4. Checks for duplicate or existing target names.
5. Prints the plan, or applies it with `--apply`.

The numbering starts at `--start` and increments by one. Existing file extensions are preserved. Hidden files are included because they are regular files. Subdirectories are skipped unless `--recursive` is used.

## Usage

```sh
renamebatch photos --prefix trip- --start 1
renamebatch photos --prefix trip- --start 1 --apply
renamebatch archive --prefix scan- --start 40 --recursive --apply
```

Flags:
- `--prefix`: text before the number; default `file-`.
- `--start`: first number; default `1`.
- `--apply`: perform the renames. Without it, the command is a dry run.
- `--overwrite`: allow a target to replace an existing file.
- `--recursive`: include files in subdirectories.

Exit codes: `0` success, `1` validation problem, `2` invalid arguments or directory.

## Example output

```text
$ python -m renamebatch.cli photos --prefix trip- --start 1 --apply
Renamed photos/beach.jpg -> photos/trip-001.jpg
Renamed photos/harbor.jpg -> photos/trip-002.jpg
Applied 2 file(s)
```

If a target already exists, nothing is renamed and the command prints the conflicting paths.

## Project layout

- `renamebatch/model.py`: dataclasses and planning helpers.
- `renamebatch/cli.py`: argument parsing and command entry point.
- `tests/test_renamebatch.py`: unittest coverage for planning and apply behavior.

## Development

Run the tests from the repository root:

```sh
python -m unittest discover -s tests -v
```

The project uses only the Python standard library.

## Limitations

The renamer is not transactional. If a rename fails midway, earlier files stay renamed. Use a dry run first and keep a backup for important directories.

License: MIT.
