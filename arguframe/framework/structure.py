"""Structure module for argumentation frameworks."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import FrozenSet, Dict, List, Optional, Set, Tuple

from arguframe.parser.annotation import Annotation, AnnotationType


@dataclass(frozen=True)
class Proposition:
    """A proposition in the argumentation framework.
    
    Represents a specific piece of information extracted from code
    (typically a TODO/FIXME comment).
    """
    
    id: str
    content: str
    source_type: AnnotationType
    line_number: int
    file_path: str
    priority: str = "medium"
    tags: FrozenSet[str] = frozenset()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "content": self.content,
            "source_type": self.source_type.value,
            "line_number": self.line_number,
            "file_path": self.file_path,
            "priority": self.priority,
            "tags": sorted(list(self.tags)),
        }


@dataclass(frozen=True)
class Argument:
    """An argument connecting propositions.
    
    Represents a relationship between propositions - typically
    when one TODO addresses a FIXME, or when one statement contradicts another.
    """
    
    id: str
    source_prop_id: str
    target_prop_id: str
    relationship: str  # "supports", "attacks", "depends_on", "supersedes"
    reason: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "source_prop_id": self.source_prop_id,
            "target_prop_id": self.target_prop_id,
            "relationship": self.relationship,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class Decision:
    """A decision made based on arguments.
    
    Represents a resolved decision with the rationale.
    """
    
    id: str
    choice: str
    rationale: str
    based_on_args: FrozenSet[str]
    timestamp: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "choice": self.choice,
            "rationale": self.rationale,
            "based_on_args": sorted(list(self.based_on_args)),
            "timestamp": self.timestamp,
        }


@dataclass
class ArgumentFramework:
    """Complete argumentation framework built from annotations.
    
    This class represents the structured output of the arguframe analysis:
    - Propositions (each TODO/FIXME is a proposition)
    - Arguments (relationships between propositions)
    - Decisions (resolved choices)
    """
    
    version: str = "1.0.0"
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    file_path: str = ""
    propositions: Dict[str, Proposition] = field(default_factory=dict)
    arguments: Dict[str, Argument] = field(default_factory=dict)
    decisions: Dict[str, Decision] = field(default_factory=dict)
    
    def __post_init__(self) -> None:
        """Ensure generated_at is frozen after dataclass init."""
        object.__setattr__(self, "generated_at", self.generated_at or datetime.now().isoformat())
    
    def add_proposition(self, prop: Proposition) -> None:
        """Add a proposition to the framework.
        
        Note: This mutates the framework. For immutable usage,
        use the builder pattern or from_annotations static method.
        """
        if not hasattr(self, 'propositions'):
            object.__setattr__(self, 'propositions', {})
        self.propositions[prop.id] = prop
    
    @classmethod
    def from_annotations(
        cls,
        annotations: List[Annotation],
        file_path: str = "",
    ) -> "ArgumentFramework":
        """Build an argument framework from a list of annotations.
        
        This is the primary factory method that converts raw
        annotations into a structured argumentation framework.
        
        Args:
            annotations: List of extracted annotations
            file_path: Path to the analyzed file
            
        Returns:
            A populated ArgumentFramework instance
        """
        framework = cls(file_path=file_path)
        
        # Generate propositions from annotations
        for idx, annotation in enumerate(annotations, start=1):
            prop_id = f"prop-{idx:04d}"
            
            # Extract tags from content if present
            tags: Set[str] = set()
            content = annotation.content
            
            # Look for @tag patterns in content
            tag_pattern = r'@(\w+)'
            found_tags = re.findall(tag_pattern, content)
            tags.update(found_tags)
            
            # Clean content by removing tags
            clean_content = re.sub(tag_pattern, '', content).strip()
            
            prop = Proposition(
                id=prop_id,
                content=clean_content,
                source_type=annotation.type,
                line_number=annotation.line_number,
                file_path=annotation.file_path,
                priority=annotation.priority,
                tags=frozenset(tags),
            )
            framework.propositions[prop_id] = prop
        
        return framework
    
    def infer_arguments(self) -> List[Argument]:
        """Infer relationships between propositions.
        
        This method analyzes the propositions to find potential
        relationships like:
        - FIXME addressing TODO
        - XXX commenting on FIXME
        - @deprecated superseding @review
        """
        arguments: List[Argument] = []
        prop_list = list(self.propositions.values())
        
        for i, prop in enumerate(prop_list):
            for j, other in enumerate(prop_list):
                if i >= j:
                    continue
                
                # Infer relationships based on priority and type
                arg = self._infer_relationship(prop, other, len(arguments))
                if arg:
                    arguments.append(arg)
        
        return arguments
    
    def _infer_relationship(
        self,
        prop1: Proposition,
        prop2: Proposition,
        arg_idx: int,
    ) -> Optional[Argument]:
        """Infer a relationship between two propositions."""
        content1_lower = prop1.content.lower()
        content2_lower = prop2.content.lower()
        
        # Case-insensitive matching for key terms
        key_terms = ["实现", "功能", "修复", "问题", "bug", "security", "performance", "优化"]
        
        # FIXME addressing TODO
        if prop1.source_type == AnnotationType.FIXME and prop2.source_type == AnnotationType.TODO:
            if self._content_related(content1_lower, content2_lower, key_terms):
                return Argument(
                    id=f"arg-{arg_idx:04d}",
                    source_prop_id=prop1.id,
                    target_prop_id=prop2.id,
                    relationship="addresses",
                    reason=f"FIXME '{prop1.content[:30]}...' addresses TODO '{prop2.content[:30]}...'",
                )
        
        # XXX as warning comment
        if prop1.source_type == AnnotationType.XXX and prop2.source_type in (AnnotationType.TODO, AnnotationType.FIXME):
            return Argument(
                id=f"arg-{arg_idx:04d}",
                source_prop_id=prop1.id,
                target_prop_id=prop2.id,
                relationship="caution",
                reason=f"XXX caution on '{prop2.content[:30]}...'",
            )
        
        return None
    
    def _content_related(
        self,
        content1: str,
        content2: str,
        key_terms: List[str],
    ) -> bool:
        """Check if two content strings might be related."""
        # Simple heuristic: share at least one key term
        for term in key_terms:
            if term in content1 and term in content2:
                return True
        return False
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "version": self.version,
            "generated_at": self.generated_at,
            "file_path": self.file_path,
            "propositions": [p.to_dict() for p in self.propositions.values()],
            "arguments": [a.to_dict() for a in self.arguments.values()],
            "decisions": [d.to_dict() for d in self.decisions.values()],
        }


# Import re for the _content_related method
import re