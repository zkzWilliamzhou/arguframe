"""Unit tests for annotation extractor."""

import pytest
from arguframe.parser.annotation import Annotation, AnnotationType
from arguframe.parser.extractor import AnnotationExtractor


class TestAnnotationExtractor:
    """Tests for AnnotationExtractor class."""
    
    def test_extract_basic_todo(self) -> None:
        """Test extracting a basic TODO comment."""
        source_code = "# TODO: 实现用户认证功能"
        extractor = AnnotationExtractor()
        
        annotations = list(extractor.extract_from_string(source_code, "test.py"))
        
        assert len(annotations) == 1
        assert annotations[0].type == AnnotationType.TODO
        assert annotations[0].content == "实现用户认证功能"
        assert annotations[0].line_number == 1
        assert annotations[0].file_path == "test.py"
    
    def test_extract_fixme(self) -> None:
        """Test extracting a FIXME comment."""
        source_code = "# FIXME: 这里的硬编码需要修复"
        extractor = AnnotationExtractor()
        
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 1
        assert annotations[0].type == AnnotationType.FIXME
        assert annotations[0].content == "这里的硬编码需要修复"
    
    def test_extract_xxx(self) -> None:
        """Test extracting an XXX comment."""
        source_code = "# XXX: 这个算法效率太低"
        extractor = AnnotationExtractor()
        
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 1
        assert annotations[0].type == AnnotationType.XXX
    
    def test_extract_multiple_annotations(self) -> None:
        """Test extracting multiple annotations from same file."""
        source_code = """# TODO: 实现数据持久化
def save_data():
    pass

# FIXME: 这里的错误处理不完整
def load_data():
    # XXX: 这个地方需要优化
    pass
"""
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code, "example.py"))
        
        assert len(annotations) == 3
        types = [a.type for a in annotations]
        assert types == [AnnotationType.TODO, AnnotationType.FIXME, AnnotationType.XXX]
    
    def test_extract_line_numbers(self) -> None:
        """Test that line numbers are correctly extracted."""
        source_code = """def foo():
    pass

# TODO: 实现这个函数
def bar():
    # FIXME: 临时方案
    return None
"""
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 2
        assert annotations[0].line_number == 4  # TODO on line 4
        assert annotations[1].line_number == 6  # FIXME on line 6
    
    def test_include_only_specific_types(self) -> None:
        """Test filtering by included types."""
        source_code = """# TODO: 任务1
# FIXME: 问题1
# XXX: 注意1
"""
        extractor = AnnotationExtractor(
            include_types=frozenset([AnnotationType.TODO, AnnotationType.FIXME])
        )
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 2
        types = {a.type for a in annotations}
        assert types == {AnnotationType.TODO, AnnotationType.FIXME}
    
    def test_exclude_specific_types(self) -> None:
        """Test filtering by excluded types."""
        source_code = """# TODO: 任务1
# FIXME: 问题1
# XXX: 注意1
"""
        extractor = AnnotationExtractor(
            exclude_types=frozenset([AnnotationType.XXX])
        )
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 2
        types = {a.type for a in annotations}
        assert types == {AnnotationType.TODO, AnnotationType.FIXME}
    
    def test_empty_source_code(self) -> None:
        """Test handling empty source code."""
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(""))
        assert len(annotations) == 0
    
    def test_no_annotations(self) -> None:
        """Test source code with no annotations."""
        source_code = """def foo():
    return 42

def bar():
    return "hello"
"""
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code))
        
        assert len(annotations) == 0


class TestAnnotationExtractorPatterns:
    """Tests for annotation extraction patterns."""
    
    def test_todo_with_colon_and_space(self) -> None:
        """Test TODO with colon and space."""
        source_code = "# TODO: 实现功能"
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code))
        assert len(annotations) == 1
        assert annotations[0].content == "实现功能"
    
    def test_todo_without_colon(self) -> None:
        """Test TODO without colon."""
        source_code = "# TODO 实现功能"
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code))
        assert len(annotations) == 1
        assert annotations[0].content == "实现功能"
    
    def test_inline_comment(self) -> None:
        """Test inline code comment."""
        source_code = "x = 1  # TODO: 这里的值需要变"
        extractor = AnnotationExtractor()
        annotations = list(extractor.extract_from_string(source_code))
        assert len(annotations) == 1
        assert annotations[0].content == "这里的值需要变"