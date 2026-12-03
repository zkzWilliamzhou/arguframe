# arguframe

> **Install note (2026-12-03):** this project is not yet published to npm/PyPI. Install directly from GitHub until the first registry release.

[![PyPI version](https://img.shields.io/pypi/v/arguframe.svg)](https://pypi.org/project/arguframe/)
[![License](https://img.shields.io/pypi/l/arguframe.svg)](LICENSE)
[![Python](https://img.shields.io/pypi/py3/arguframe.svg)](https://pypi.org/project/arguframe/)
[![Tests](https://github.com/arguframe/arguframe/actions/workflows/tests.yml/badge.svg)](https://github.com/arguframe/arguframe/actions)

Transform code TODO/FIXME annotations into structured argumentation frameworks.

## 项目概览

从代码中的TODO/FIXME/XXX等评论，构建语义化的论证框架，展示设计决策的论证过程。

**核心价值**：将碎片化的开发者意图转化为结构化的决策依据。

## 安装

```bash
pip install "git+https://github.com/zkzWilliamzhou/arguframe.git"
```

## 使用

### 基础用法

```bash
# 分析单个文件
arguframe analyze example.py

# 分析目录
arguframe analyze --format json src/

# 输出到文件
arguframe analyze example.py -o output.json
```

### 输出格式

#### JSON格式
```json
{
  "version": "1.0.0",
  "propositions": [
    {
      "id": "prop-001",
      "content": "实现数据持久化",
      "source": "TODO",
      "timestamp": "2024-01-15T10:30:00"
    }
  ],
  "arguments": [...],
  "decisions": [...]
}
```

## 命令行选项

| 选项 | 缩写 | 说明 |
|------|------|------|
| `--format` | `-f` | 输出格式: json/markdown/text |
| `--output` | `-o` | 输出文件路径 |
| `--include` | `-i` | 包含的注释类型（逗号分隔） |
| `--exclude` | `-e` | 排除的注释类型（逗号分隔） |
| `--recursive` | `-r` | 递归分析子目录 |
| `--no-metadata` | | 移除作者/时间戳元数据 |

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/

# 代码审计
python scripts/audit.py
```

## 许可证

MIT License