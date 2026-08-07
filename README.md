# wordfreq-cli

Word counts for plain text files, with ties broken by first appearance rather
than dictionary order. Stdlib only, no config files, no state on disk.

## Quick start

    python -m wordfreq.cli notes/*.txt --top 20

Or install the console script:

    python -m pip install --user .
    wordfreq notes/*.txt --top 20

## Flags

| flag | default | what it does |
| --- | --- | --- |
| `PATH...` | required | files or globs; repeats are de-duplicated |
| `--top N` | `20` | rows to print, must be >= 1 |
| `--min-length N` | `1` | drop tokens shorter than N characters |
| `--min-count N` | `1` | drop words seen fewer than N times |
| `--case-sensitive` | off | keep `Path` and `path` apart |
| `--json` | off | JSON payload instead of a table |

Exit codes: `0` when at least one file was read, `2` when no file matched or a
flag value is out of range. Unreadable files are reported on stderr and
skipped; undecodable bytes are replaced, not fatal.

## Sample

`notes/monday.txt`:

    PATH audit: PATH still points at the old venv.
    HOME is fine. PATH is not.

`notes/tuesday.txt`:

    venv rebuilt, PATH clean.

    $ python -m wordfreq.cli notes/*.txt --top 5
    word   count   share
    path       4  21.05%
    is         2  10.53%
    venv       2  10.53%
    audit      1   5.26%
    still      1   5.26%

`is` was read before `venv`, so it wins the tie. First appearance decides,
not alphabetical order and not hash order.

## JSON mode

    $ python -m wordfreq.cli notes/*.txt --top 2 --json
    {
      "files": 2,
      "tokens": 19,
      "words": 14,
      "top": [
        {"count": 4, "word": "path"},
        {"count": 2, "word": "is"}
      ]
    }

`tokens` counts every kept token, `words` counts distinct entries.

## Tests

    python -m unittest discover -s tests -v

Source: https://github.com/vl-box/wordfreq-cli
