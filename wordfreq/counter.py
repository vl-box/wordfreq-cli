"""Tokenising and counting helpers for wordfreq."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Iterator

TOKEN_RE = re.compile(r"[A-Za-z0-9_']+")


class Counts:
    """Frequency table that remembers when each word first appeared."""

    def __init__(self) -> None:
        self.totals: dict[str, int] = {}
        self.first_seen: dict[str, int] = {}
        self._cursor = 0

    def add(self, word: str, amount: int = 1) -> None:
        if word not in self.totals:
            self.totals[word] = 0
            self.first_seen[word] = self._cursor
            self._cursor += 1
        self.totals[word] += amount

    def merge(self, other: 'Counts') -> None:
        for word in sorted(other.totals, key=lambda item: other.first_seen[item]):
            self.add(word, other.totals[word])

    def ranked(self, limit=None, min_count: int = 1):
        rows = [(word, count) for word, count in self.totals.items() if count >= min_count]
        rows.sort(key=lambda row: (-row[1], self.first_seen[row[0]], row[0]))
        if limit is not None:
            rows = rows[:limit]
        return rows

    def __len__(self) -> int:
        return len(self.totals)


def tokenize(text: str, min_length: int = 1, case_sensitive: bool = False) -> Iterator[str]:
    if not case_sensitive:
        text = text.lower()
    for match in TOKEN_RE.finditer(text):
        token = match.group(0).strip("'")
        if len(token) >= min_length:
            yield token


def count_text(text, counts=None, min_length=1, case_sensitive=False):
    if counts is None:
        counts = Counts()
    for token in tokenize(text, min_length=min_length, case_sensitive=case_sensitive):
        counts.add(token)
    return counts


def iter_paths(patterns: Iterable[str]) -> Iterator[Path]:
    seen = set()
    for pattern in patterns:
        candidate = Path(pattern)
        if any(char in pattern for char in '*?['):
            matches = sorted(candidate.parent.glob(candidate.name))
        else:
            matches = [candidate]
        for path in matches:
            if not path.is_file():
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            yield path


def count_files(patterns, min_length=1, case_sensitive=False):
    counts = Counts()
    read = 0
    skipped = []
    for path in iter_paths(patterns):
        try:
            text = path.read_text(encoding='utf-8', errors='replace')
        except OSError as exc:
            skipped.append((str(path), exc.strerror or str(exc)))
            continue
        count_text(text, counts, min_length=min_length, case_sensitive=case_sensitive)
        read += 1
    return counts, read, skipped
