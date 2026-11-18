"""Formatter module for outputting argumentation frameworks."""

from arguframe.formatter.json import JSONFormatter
from arguframe.formatter.markdown import MarkdownFormatter

__all__ = ["JSONFormatter", "MarkdownFormatter"]