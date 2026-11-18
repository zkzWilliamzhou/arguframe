"""Integration tests for CLI."""

import json
import subprocess
import tempfile
from pathlib import Path

import pytest


class TestCLI:
    """Tests for command-line interface."""
    
    def test_analyze_file(self, tmp_path: Path) -> None:
        """Test analyzing a single file."""
        # Create test file
        test_file = tmp_path / "test.py"
        test_file.write_text("# TODO: 实现这个功能\nprint('hello')\n")
        
        result = subprocess.run(
            ["python", "-m", "arguframe", "analyze", str(test_file)],
            capture_output=True,
            text=True,
            cwd="/Users/zkz/Library/CloudStorage/OneDrive-Personal/spaces/2026_11_16_19-42-47/projects/arguframe",
        )
        
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert len(data["propositions"]) == 1
        assert data["propositions"][0]["content"] == "实现这个功能"
    
    def test_analyze_directory(self, tmp_path: Path) -> None:
        """Test analyzing a directory."""
        # Create test files
        (tmp_path / "file1.py").write_text("# TODO: 任务1\n")
        (tmp_path / "file2.py").write_text("# FIXME: 问题1\n")
        
        result = subprocess.run(
            ["python", "-m", "arguframe", "analyze", str(tmp_path)],
            capture_output=True,
            text=True,
            cwd="/Users/zkz/Library/CloudStorage/OneDrive-Personal/spaces/2026_11_16_19-42-47/projects/arguframe",
        )
        
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert len(data["propositions"]) == 2
    
    def test_output_to_file(self, tmp_path: Path) -> None:
        """Test outputting to a file."""
        test_file = tmp_path / "test.py"
        test_file.write_text("# TODO: 测试\n")
        output_file = tmp_path / "output.json"
        
        result = subprocess.run(
            ["python", "-m", "arguframe", "analyze", str(test_file), "-o", str(output_file)],
            capture_output=True,
            text=True,
            cwd="/Users/zkz/Library/CloudStorage/OneDrive-Personal/spaces/2026_11_16_19-42-47/projects/arguframe",
        )
        
        assert result.returncode == 0
        content = output_file.read_text()
        data = json.loads(content)
        assert data["propositions"][0]["content"] == "测试"
    
    def test_markdown_output(self, tmp_path: Path) -> None:
        """Test markdown output format."""
        test_file = tmp_path / "test.py"
        test_file.write_text("# TODO: 实现功能\n")
        
        result = subprocess.run(
            ["python", "-m", "arguframe", "analyze", str(test_file), "-f", "markdown"],
            capture_output=True,
            text=True,
            cwd="/Users/zkz/Library/CloudStorage/OneDrive-Personal/spaces/2026_11_16_19-42-47/projects/arguframe",
        )
        
        assert result.returncode == 0
        assert "## 命题" in result.stdout or "## Propositions" in result.stdout
        assert "实现功能" in result.stdout


class TestEndToEnd:
    """End-to-end tests."""
    
    def test_full_workflow(self, tmp_path: Path) -> None:
        """Test complete workflow from file to output."""
        # Create a realistic Python file with multiple annotations
        source_code = '''
"""用户认证模块"""

import hashlib

# TODO: 实现密码加密
def hash_password(password: str) -> str:
    return password

# FIXME: 这里的哈希算法不安全
def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

# XXX: 这个地方需要优化性能
def authenticate(username: str, password: str) -> dict:
    # @review: 这里的数据库查询应该批量处理
    user = {"username": username, "password": hashed}
    result = verify_password(password, user["password"])
    return {"success": result, "user": user if result else None}
'''
        source_file = tmp_path / "auth.py"
        source_file.write_text(source_code)
        
        result = subprocess.run(
            ["python", "-m", "arguframe", "analyze", str(source_file)],
            capture_output=True,
            text=True,
            cwd="/Users/zkz/Library/CloudStorage/OneDrive-Personal/spaces/2026_11_16_19-42-47/projects/arguframe",
        )
        
        assert result.returncode == 0
        data = json.loads(result.stdout)
        
        # Verify all annotations were found
        assert len(data["propositions"]) >= 4
        
        # Verify structure
        assert "version" in data
        assert "generated_at" in data
        assert "propositions" in data