"""Unit tests for argumentation framework structure."""

import pytest
from arguframe.parser.annotation import Annotation, AnnotationType
from arguframe.framework.structure import (
    ArgumentFramework,
    Proposition,
    Argument,
    Decision,
)


class TestProposition:
    """Tests for Proposition dataclass."""
    
    def test_create_proposition(self) -> None:
        """Test creating a proposition."""
        prop = Proposition(
            id="prop-0001",
            content="实现用户认证",
            source_type=AnnotationType.TODO,
            line_number=10,
            file_path="auth.py",
        )
        
        assert prop.id == "prop-0001"
        assert prop.content == "实现用户认证"
        assert prop.source_type == AnnotationType.TODO
        assert prop.priority == "medium"
        assert prop.tags == frozenset()
    
    def test_proposition_with_tags(self) -> None:
        """Test proposition with tags."""
        prop = Proposition(
            id="prop-0002",
            content="实现安全功能",
            source_type=AnnotationType.FIXME,
            line_number=20,
            file_path="security.py",
            priority="high",
            tags=frozenset(["security", "auth"]),
        )
        
        assert prop.priority == "high"
        assert "security" in prop.tags
        assert "auth" in prop.tags
    
    def test_proposition_to_dict(self) -> None:
        """Test converting proposition to dictionary."""
        prop = Proposition(
            id="prop-0001",
            content="测试",
            source_type=AnnotationType.TODO,
            line_number=1,
            file_path="test.py",
        )
        
        result = prop.to_dict()
        assert result["id"] == "prop-0001"
        assert result["content"] == "测试"
        assert result["source_type"] == "TODO"
        assert result["line_number"] == 1


class TestArgument:
    """Tests for Argument dataclass."""
    
    def test_create_argument(self) -> None:
        """Test creating an argument."""
        arg = Argument(
            id="arg-0001",
            source_prop_id="prop-0002",
            target_prop_id="prop-0001",
            relationship="addresses",
            reason="FIXME addresses TODO",
        )
        
        assert arg.id == "arg-0001"
        assert arg.source_prop_id == "prop-0002"
        assert arg.target_prop_id == "prop-0001"
        assert arg.relationship == "addresses"
    
    def test_argument_to_dict(self) -> None:
        """Test converting argument to dictionary."""
        arg = Argument(
            id="arg-0001",
            source_prop_id="prop-0002",
            target_prop_id="prop-0001",
            relationship="addresses",
            reason="Reason text",
        )
        
        result = arg.to_dict()
        assert result["id"] == "arg-0001"
        assert result["relationship"] == "addresses"


class TestDecision:
    """Tests for Decision dataclass."""
    
    def test_create_decision(self) -> None:
        """Test creating a decision."""
        dec = Decision(
            id="dec-0001",
            choice="采用SQLite存储",
            rationale="简单易用，适合中小型项目",
            based_on_args=frozenset(["arg-0001", "arg-0002"]),
            timestamp="2024-01-15T10:00:00",
        )
        
        assert dec.id == "dec-0001"
        assert dec.choice == "采用SQLite存储"
        assert "arg-0001" in dec.based_on_args


class TestArgumentFramework:
    """Tests for ArgumentFramework class."""
    
    def test_create_framework(self) -> None:
        """Test creating an empty framework."""
        framework = ArgumentFramework()
        
        assert framework.version == "1.0.0"
        assert len(framework.propositions) == 0
        assert len(framework.arguments) == 0
        assert len(framework.decisions) == 0
    
    def test_framework_with_file_path(self) -> None:
        """Test framework with file path."""
        framework = ArgumentFramework(file_path="src/main.py")
        
        assert framework.file_path == "src/main.py"
    
    def test_from_annotations(self) -> None:
        """Test building framework from annotations."""
        annotations = [
            Annotation(
                type=AnnotationType.TODO,
                content="实现认证",
                line_number=10,
                file_path="auth.py",
            ),
            Annotation(
                type=AnnotationType.FIXME,
                content="修复bug",
                line_number=20,
                file_path="auth.py",
            ),
        ]
        
        framework = ArgumentFramework.from_annotations(annotations, "auth.py")
        
        assert len(framework.propositions) == 2
        props = list(framework.propositions.values())
        assert props[0].content == "实现认证"
        assert props[1].content == "修复bug"
    
    def test_from_annotations_with_tags(self) -> None:
        """Test that tags are extracted from annotation content."""
        annotations = [
            Annotation(
                type=AnnotationType.TODO,
                content="实现@security 功能@auth",
                line_number=1,
                file_path="test.py",
            ),
        ]
        
        framework = ArgumentFramework.from_annotations(annotations)
        prop = list(framework.propositions.values())[0]
        
        assert "security" in prop.tags
        assert "auth" in prop.tags
        # Content should have tags removed
        assert "@security" not in prop.content
        assert "@auth" not in prop.content
    
    def test_to_dict(self) -> None:
        """Test converting framework to dictionary."""
        framework = ArgumentFramework(file_path="test.py")
        framework.propositions["prop-0001"] = Proposition(
            id="prop-0001",
            content="测试",
            source_type=AnnotationType.TODO,
            line_number=1,
            file_path="test.py",
        )
        
        result = framework.to_dict()
        
        assert "version" in result
        assert "propositions" in result
        assert len(result["propositions"]) == 1
    
    def test_infer_arguments(self) -> None:
        """Test inferring arguments between propositions."""
        annotations = [
            Annotation(
                type=AnnotationType.TODO,
                content="实现用户认证功能",
                line_number=10,
                file_path="auth.py",
            ),
            Annotation(
                type=AnnotationType.FIXME,
                content="FIXME: 修复认证功能bug",
                line_number=20,
                file_path="auth.py",
            ),
        ]
        
        framework = ArgumentFramework.from_annotations(annotations)
        args = framework.infer_arguments()
        
        # FIXME addressing TODO
        assert len(args) >= 1
        if args:
            assert args[0].relationship == "addresses"