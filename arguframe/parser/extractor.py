"""Extractor module for extracting annotations from source code."""

import re
from typing import FrozenSet, Generator, List, Optional

from arguframe.parser.annotation import (
    Annotation,
    AnnotationType,
)


class AnnotationExtractor:
    """Extracts annotations from Python source code.
    
    This class analyzes source code files and extracts structured
    annotation data (TODO, FIXME, XXX, etc.) that can be used
    for argumentation frameworks and decision documentation.
    """
    
    # Default patterns for each annotation type
    DEFAULT_PATTERNS = {
        AnnotationType.TODO: r"# TODO[:\s]*(.*?)(?=\n|$)",
        AnnotationType.FIXME: r"# FIXME[:\s]*(.*?)(?=\n|$)",
        AnnotationType.XXX: r"# XXX[:\s]*(.*?)(?=\n|$)",
        AnnotationType.DEPRECATED: r"# @deprecated[:\s]*(.*?)(?=\n|$)",
        AnnotationType.HACK: r"# @hack[:\s]*(.*?)(?=\n|$)",
        AnnotationType.WARNING: r"# @warning[:\s]*(.*?)(?=\n|$)",
        AnnotationType.NOTE: r"# @note[:\s]*(.*?)(?=\n|$)",
        AnnotationType.IMPORTANT: r"# @important[:\s]*(.*?)(?=\n|$)",
        AnnotationType.REVIEW: r"# @review[:\s]*(.*?)(?=\n|$)",
    }
    
    def __init__(
        self,
        include_types: Optional[FrozenSet[AnnotationType]] = None,
        exclude_types: Optional[FrozenSet[AnnotationType]] = None,
    ) -> None:
        """Initialize the extractor.
        
        Args:
            include_types: Only extract these annotation types. If None, extract all.
            exclude_types: Exclude these annotation types.
        """
        if include_types and exclude_types and include_types & exclude_types:
            raise ValueError("include_types and exclude_types must be disjoint")
        
        self.include_types = include_types
        self.exclude_types = exclude_types or frozenset()
    
    def extract_from_file(
        self,
        file_path: str,
        encoding: str = "utf-8",
    ) -> Generator[Annotation, None, None]:
        """Extract annotations from a file.
        
        Args:
            file_path: Path to the source file.
            encoding: File encoding (default: utf-8).
            
        Yields:
            Annotation objects for each found comment.
        """
        with open(file_path, "r", encoding=encoding) as f:
            source_code = f.read()
        
        yield from self.extract_from_string(source_code, file_path)
    
    def extract_from_string(
        self,
        source_code: str,
        file_path: str = "<string>",
    ) -> Generator[Annotation, None, None]:
        """Extract annotations from a string of source code.
        
        Args:
            source_code: The source code to analyze.
            file_path: Path to the source file (for metadata).
            
        Yields:
            Annotation objects for each found comment.
        """
        lines = source_code.split("\n")
        
        for line_num, line in enumerate(lines, start=1):
            for annotation_type, pattern in self.DEFAULT_PATTERNS.items():
                # Skip if type is excluded
                if annotation_type in self.exclude_types:
                    continue
                # Skip if type is not included (when include_types is set)
                if self.include_types and annotation_type not in self.include_types:
                    continue
                
                match = re.search(pattern, line)
                if match:
                    content = match.group(1).strip()
                    if content:  # Only yield non-empty content
                        yield Annotation(
                            type=annotation_type,
                            content=content,
                            line_number=line_num,
                            file_path=file_path,
                        )
    
    def extract_from_lines(
        self,
        lines: List[str],
        file_path: str = "<string>",
    ) -> Generator[Annotation, None, None]:
        """Extract annotations from a list of lines.
        
        Args:
            lines: List of source code lines.
            file_path: Path to the source file (for metadata).
            
        Yields:
            Annotation objects for each found comment.
        """
        source_code = "\n".join(lines)
        yield from self.extract_from_string(source_code, file_path)
    
    def get_types_analyzed(self) -> List[AnnotationType]:
        """Return the list of annotation types that will be analyzed."""
        if self.include_types:
            return sorted(list(self.include_types))
        return sorted([t for t in self.DEFAULT_PATTERNS.keys() if t not in self.exclude_types])