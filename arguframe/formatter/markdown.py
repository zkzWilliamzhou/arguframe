"""Markdown formatter for argumentation frameworks."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from arguframe.framework.structure import ArgumentFramework


class MarkdownFormatter:
    """Format argumentation frameworks as Markdown.
    
    This formatter outputs human-readable Markdown documents that
    can be used for documentation, PR comments, or sharing insights.
    """
    
    def __init__(self, include_frontmatter: bool = True) -> None:
        """Initialize the Markdown formatter.
        
        Args:
            include_frontmatter: Whether to include YAML frontmatter
        """
        self.include_frontmatter = include_frontmatter
    
    def format(self, framework: "ArgumentFramework") -> str:
        """Format the argumentation framework as Markdown.
        
        Args:
            framework: The argumentation framework to format
            
        Returns:
            Markdown string representation
        """
        parts = []
        
        # Frontmatter
        if self.include_frontmatter:
            parts.append("---")
            parts.append(f"title: 论证框架")
            parts.append(f"generated_at: {framework.generated_at}")
            parts.append(f"file_path: {framework.file_path}")
            parts.append("---")
            parts.append("")
        
        # Title
        parts.append(f"# 论证框架")
        parts.append("")
        parts.append(f"**分析文件**：`{framework.file_path}`")
        parts.append(f"**生成时间**：{framework.generated_at}")
        parts.append("")
        
        # Propositions
        if framework.propositions:
            parts.append("## 命题 (Propositions)")
            parts.append("")
            for prop in sorted(framework.propositions.values(), key=lambda p: p.line_number):
                priority_emoji = {
                    "high": "🔴",
                    "critical": "🚨",
                    "medium": "🟡",
                    "low": "🟢",
                }.get(prop.priority, "⚪")
                
                parts.append(f"### {prop.id}")
                parts.append(f"- **类型**：{prop.source_type.value}")
                parts.append(f"- **优先级**：{priority_emoji} {prop.priority}")
                parts.append(f"- **行号**：{prop.line_number}")
                parts.append(f"- **内容**：{prop.content}")
                if prop.tags:
                    parts.append(f"- **标签**：{', '.join(sorted(prop.tags))}")
                parts.append("")
        
        # Arguments
        if framework.arguments:
            parts.append("## 论证 (Arguments)")
            parts.append("")
            for arg in sorted(framework.arguments.values(), key=lambda a: a.id):
                parts.append(f"### {arg.id}")
                parts.append(f"- **关系**：{arg.relationship}")
                parts.append(f"- **依据**：{arg.source_prop_id} → {arg.target_prop_id}")
                parts.append(f"- **理由**：{arg.reason}")
                parts.append("")
        
        # Decisions
        if framework.decisions:
            parts.append("## 决策 (Decisions)")
            parts.append("")
            for dec in sorted(framework.decisions.values(), key=lambda d: d.id):
                parts.append(f"### {dec.id}")
                parts.append(f"- **选择**：{dec.choice}")
                parts.append(f"- **理由**：{dec.rationale}")
                parts.append(f"- **依据**：{', '.join(sorted(dec.based_on_args))}")
                parts.append(f"- **时间**：{dec.timestamp}")
                parts.append("")
        
        # Summary
        parts.append("## 统计")
        parts.append("")
        parts.append(f"| 类型 | 数量 |")
        parts.append(f"|------|------|")
        parts.append(f"| 命题 | {len(framework.propositions)} |")
        parts.append(f"| 论证 | {len(framework.arguments)} |")
        parts.append(f"| 决策 | {len(framework.decisions)} |")
        parts.append("")
        
        return "\n".join(parts)
    
    def to_document(self, framework: "ArgumentFramework") -> str:
        """Alias for format() method."""
        return self.format(framework)