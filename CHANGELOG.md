# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-01-15

### Added
- Initial release
- `annotate` - Extract TODO/FIXME/XXX annotations from source code
- `framework` - Build argumentation frameworks from annotations
- `json` - Output argumentation frameworks as JSON
- `markdown` - Output argumentation frameworks as Markdown
- Support for Python files (.py, .pyi)
- Support for multiple annotation types (TODO, FIXME, XXX, @deprecated, @hack, @warning)
- Tag extraction from annotation content
- Priority inference based on annotation type
- CLI interface with subcommands (analyze)
- File and directory analysis with recursion
- Output to file option
- Include/exclude annotation types filters