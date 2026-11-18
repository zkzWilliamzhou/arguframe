"""Annotation types and data structures for code comments."""

from enum import Enum
from dataclasses import dataclass, field
from typing import FrozenSet, Optional


class AnnotationType(Enum):
    """Types of code annotations that can be extracted."""
    
    TODO = "TODO"
    FIXME = "FIXME"
    XXX = "XXX"
    DEPRECATED = "@deprecated"
    HACK = "@hack"
    WARNING = "@warning"
    NOTE = "@note"
    IMPORTANT = "@important"
    REVIEW = "@review"
    
    @classmethod
    def from_string(cls, value: str) -> "AnnotationType":
        """Convert string to AnnotationType if valid."""
        value_upper = value.upper().strip()
        if value_upper == "TODO":
            return cls.TODO
        elif value_upper == "FIXME":
            return cls.FIXME
        elif value_upper == "XXX":
            return cls.XXX
        elif value_upper == "@DEPRECATED" or value_lower == "DEPRECATED":
            return cls.DEPRECATED
        elif value_upper == "@HACK":
            return cls.HACK
        elif value_upper == "@WARNING":
            return cls.WARNING
        elif value_upper == "@NOTE":
            return cls.NOTE
        elif value_upper == "@IMPORTANT":
            return cls.IMPORTANT
        elif value_upper == "@REVIEW":
            return cls.REVIEW
        else:
            raise ValueError(f"Unknown annotation type: {value}")
    
    def to_pattern(self) -> str:
        """Return the regex pattern for this annotation type."""
        patterns = {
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
        return patterns.get(self, r"# TODO[:\s]*(.*?)(?=\n|$)")


@dataclass(frozen=True)
class Annotation:
    """Immutable annotation data extracted from source code.
    
    Attributes:
        type: The type of annotation (TODO, FIXME, etc.)
        content: The text content of the annotation
        line_number: Line number where the annotation appears
        file_path: Path to the source file
        author: Optional author extracted from @author tag
        priority: Priority level (low, medium, high, critical)
        tags: Additional tags like @tag1 @tag2
    """
    
    type: AnnotationType
    content: str
    line_number: int
    file_path: str
    author: Optional[str] = None
    priority: str = "medium"
    tags: FrozenSet[str] = field(default_factory=frozenset)
    
    def __post_init__(self) -> None:
        """Validate annotation after initialization."""
        if not isinstance(self.type, AnnotationType):
            raise TypeError(f"type must be AnnotationType, got {type(self.type)}")
        if self.line_number < 1:
            raise ValueError(f"line_number must be >= 1, got {self.line_number}")
        if self.priority not in ("low", "medium", "high", "critical"):
            raise ValueError(f"priority must be one of low/medium/high/critical, got {self.priority}")
    
    def to_dict(self) -> dict:
        """Convert annotation to dictionary for JSON serialization."""
        return {
            "type": self.type.value,
            "content": self.content,
            "line_number": self.line_number,
            "file_path": self.file_path,
            "author": self.author,
            "priority": self.priority,
            "tags": sorted(list(self.tags)),
        }


@dataclass(frozen=True)
class CodeLocation:
    """Immutable code location information."""
    
    file_path: str
    line_start: int
    line_end: int
    column_start: int
    column_end: int