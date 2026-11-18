"""Unit tests for annotation types and data structures."""

import pytest
from arguframe.parser.annotation import (
    Annotation,
    AnnotationType,
    CodeLocation,
)


class TestAnnotationType:
    """Tests for AnnotationType enum."""
    
    def test_annotation_types_exist(self) -> None:
        """Verify all expected annotation types exist."""
        assert AnnotationType.TODO.value == "TODO"
        assert AnnotationType.FIXME.value == "FIXME"
        assert AnnotationType.XXX.value == "XXX"
        assert AnnotationType.DEPRECATED.value == "@deprecated"
        assert AnnotationType.HACK.value == "@hack"
        assert AnnotationType.WARNING.value == "@warning"
    
    def test_from_string_valid(self) -> None:
        """Test converting valid strings to AnnotationType."""
        assert AnnotationType.from_string("TODO") == AnnotationType.TODO
        assert AnnotationType.from_string("todo") == AnnotationType.TODO
        assert AnnotationType.from_string("FIXME") == AnnotationType.FIXME
        assert AnnotationType.from_string("XXX") == AnnotationType.XXX
        assert AnnotationType.from_string("@deprecated") == AnnotationType.DEPRECATED
        assert AnnotationType.from_string("@hack") == AnnotationType.HACK
    
    def test_from_string_invalid(self) -> None:
        """Test converting invalid strings raises ValueError."""
        with pytest.raises(ValueError):
            AnnotationType.from_string("INVALID")
    
    def test_to_pattern(self) -> None:
        """Test regex pattern generation."""
        pattern = AnnotationType.TODO.to_pattern()
        assert "TODO" in pattern
        assert ".*?" in pattern  # Non-greedy match


class TestAnnotation:
    """Tests for Annotation dataclass."""
    
    def test_create_basic_annotation(self) -> None:
        """Test creating a basic annotation."""
        annotation = Annotation(
            type=AnnotationType.TODO,
            content="实现用户认证",
            line_number=10,
            file_path="src/auth.py",
        )
        assert annotation.type == AnnotationType.TODO
        assert annotation.content == "实现用户认证"
        assert annotation.line_number == 10
        assert annotation.file_path == "src/auth.py"
        assert annotation.author is None
        assert annotation.priority == "medium"
        assert annotation.tags == frozenset()
    
    def test_create_annotation_with_all_fields(self) -> None:
        """Test creating an annotation with all fields."""
        annotation = Annotation(
            type=AnnotationType.FIXME,
            content="临时方案",
            line_number=25,
            file_path="src/main.py",
            author="john",
            priority="high",
            tags=frozenset(["security", "critical"]),
        )
        assert annotation.author == "john"
        assert annotation.priority == "high"
        assert "security" in annotation.tags
    
    def test_invalid_line_number(self) -> None:
        """Test that invalid line number raises ValueError."""
        with pytest.raises(ValueError):
            Annotation(
                type=AnnotationType.TODO,
                content="test",
                line_number=0,
                file_path="test.py",
            )
    
    def test_invalid_priority(self) -> None:
        """Test that invalid priority raises ValueError."""
        with pytest.raises(ValueError):
            Annotation(
                type=AnnotationType.TODO,
                content="test",
                line_number=1,
                file_path="test.py",
                priority="urgent",
            )
    
    def test_frozen_immutability(self) -> None:
        """Test that Annotation is immutable (frozen)."""
        annotation = Annotation(
            type=AnnotationType.TODO,
            content="test",
            line_number=1,
            file_path="test.py",
        )
        with pytest.raises(AttributeError):
            annotation.content = "changed"  # type: ignore
    
    def test_annotation_equality(self) -> None:
        """Test annotation equality based on fields."""
        a1 = Annotation(
            type=AnnotationType.TODO,
            content="test",
            line_number=1,
            file_path="test.py",
        )
        a2 = Annotation(
            type=AnnotationType.TODO,
            content="test",
            line_number=1,
            file_path="test.py",
        )
        assert a1 == a2
    
    def test_annotation_to_dict(self) -> None:
        """Test converting annotation to dictionary."""
        annotation = Annotation(
            type=AnnotationType.TODO,
            content="实现功能",
            line_number=5,
            file_path="app.py",
            priority="high",
        )
        result = annotation.to_dict()
        assert result["type"] == "TODO"
        assert result["content"] == "实现功能"
        assert result["line_number"] == 5
        assert result["priority"] == "high"


class TestCodeLocation:
    """Tests for CodeLocation dataclass."""
    
    def test_create_code_location(self) -> None:
        """Test creating a code location."""
        location = CodeLocation(
            file_path="src/main.py",
            line_start=10,
            line_end=20,
            column_start=4,
            column_end=100,
        )
        assert location.file_path == "src/main.py"
        assert location.line_start == 10
        assert location.line_end == 20