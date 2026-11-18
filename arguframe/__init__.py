"""arguframe - Transform code TODO/FIXME into argumentation frameworks."""

__version__ = "0.1.0"
__author__ = "WorkBuddy"

from arguframe.parser.annotation import Annotation, AnnotationType
from arguframe.parser.extractor import AnnotationExtractor
from arguframe.framework.structure import ArgumentFramework
from arguframe.formatter.json import JSONFormatter
from arguframe.formatter.markdown import MarkdownFormatter

__all__ = [
    "Annotation",
    "AnnotationType", 
    "AnnotationExtractor",
    "ArgumentFramework",
    "JSONFormatter",
    "MarkdownFormatter",
]