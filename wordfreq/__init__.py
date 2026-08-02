"""wordfreq: stable word frequency counts for plain text files."""

from .counter import Counts, count_files, count_text, tokenize

__all__ = ['Counts', 'count_files', 'count_text', 'tokenize']
__version__ = '0.2.0'
