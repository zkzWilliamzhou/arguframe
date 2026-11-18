"""JSON formatter for argumentation frameworks."""

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from arguframe.framework.structure import ArgumentFramework


class JSONFormatter:
    """Format argumentation frameworks as JSON.
    
    This formatter outputs structured, deterministic JSON that can be
    easily consumed by other tools or stored for later analysis.
    """
    
    def __init__(self, indent: int = 2, sort_keys: bool = True) -> None:
        """Initialize the JSON formatter.
        
        Args:
            indent: JSON indentation level (default: 2)
            sort_keys: Whether to sort dictionary keys for deterministic output
        """
        self.indent = indent
        self.sort_keys = sort_keys
    
    def format(self, framework: "ArgumentFramework") -> str:
        """Format the argumentation framework as JSON string.
        
        Args:
            framework: The argumentation framework to format
            
        Returns:
            JSON string representation
        """
        data = framework.to_dict()
        return json.dumps(
            data,
            indent=self.indent,
            sort_keys=self.sort_keys,
            ensure_ascii=False,
        )
    
    def dumps(self, framework: "ArgumentFramework") -> str:
        """Alias for format() method."""
        return self.format(framework)
    
    def serialize(self, framework: "ArgumentFramework") -> bytes:
        """Serialize framework to UTF-8 encoded bytes."""
        return self.format(framework).encode("utf-8")