"""Command-line interface for arguframe."""

import argparse
import json
import sys
from pathlib import Path
from typing import FrozenSet, List, Optional

from arguframe.parser.annotation import AnnotationType
from arguframe.parser.extractor import AnnotationExtractor
from arguframe.framework.structure import ArgumentFramework
from arguframe.formatter.json import JSONFormatter
from arguframe.formatter.markdown import MarkdownFormatter


def parse_args(args: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command line arguments.
    
    Args:
        args: Command line arguments (default: sys.argv)
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog="arguframe",
        description="Transform code TODO/FIXME annotations into structured argumentation frameworks.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  arguframe analyze example.py
  arguframe analyze src/ -r -f json
  arguframe analyze app.py -o output.json
  arguframe analyze . --include TODO,FIXME,XXX
        """,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze source code and generate argumentation framework",
    )
    
    analyze_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to source file or directory (default: current directory)",
    )
    
    analyze_parser.add_argument(
        "-f", "--format",
        choices=["json", "markdown", "text"],
        default="json",
        help="Output format (default: json)",
    )
    
    analyze_parser.add_argument(
        "-o", "--output",
        help="Output file path (default: stdout)",
    )
    
    analyze_parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Recursively analyze directories",
    )
    
    analyze_parser.add_argument(
        "-i", "--include",
        type=lambda s: frozenset([
            AnnotationType.from_string(t.strip())
            for t in s.split(",")
        ]),
        help="Comma-separated list of annotation types to include (e.g., TODO,FIXME,XXX)",
    )
    
    analyze_parser.add_argument(
        "-e", "--exclude",
        type=lambda s: frozenset([
            AnnotationType.from_string(t.strip())
            for t in s.split(",")
        ]),
        help="Comma-separated list of annotation types to exclude",
    )
    
    analyze_parser.add_argument(
        "--no-metadata",
        action="store_true",
        help="Remove author and timestamp metadata",
    )
    
    # Version command
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    
    return parser.parse_args(args)


def get_python_files(
    path: str,
    recursive: bool = False,
    include_types: Optional[FrozenSet[AnnotationType]] = None,
    exclude_types: Optional[FrozenSet[AnnotationType]] = None,
) -> List[Path]:
    """Get list of Python files to analyze.
    
    Args:
        path: Path to file or directory
        recursive: Whether to search recursively
        include_types: Types to include
        exclude_types: Types to exclude
        
    Returns:
        List of Python file paths
    """
    path_obj = Path(path)
    
    if path_obj.is_file():
        if path_obj.suffix in (".py", ".pyi"):
            return [path_obj]
        return []
    
    python_files = []
    for python_file in path_obj.rglob("*.py") if recursive else path_obj.glob("*.py"):
        if not any(excl in str(python_file) for excl in ["__pycache__", ".venv", "venv", "/.git/"]):
            python_files.append(python_file)
    
    return sorted(python_files)


def analyze_path(
    path: str,
    recursive: bool = False,
    include_types: Optional[FrozenSet[AnnotationType]] = None,
    exclude_types: Optional[FrozenSet[AnnotationType]] = None,
) -> ArgumentFramework:
    """Analyze a path and build argumentation framework.
    
    Args:
        path: Path to analyze
        recursive: Whether to search recursively
        include_types: Annotation types to include
        exclude_types: Annotation types to exclude
        
    Returns:
        Built argumentation framework
    """
    extractor = AnnotationExtractor(
        include_types=include_types,
        exclude_types=exclude_types,
    )
    
    python_files = get_python_files(path, recursive)
    all_annotations = []
    
    for file_path in python_files:
        try:
            for annotation in extractor.extract_from_file(str(file_path)):
                all_annotations.append(annotation)
        except Exception as e:
            print(f"Warning: Could not process {file_path}: {e}", file=sys.stderr)
    
    # Build framework from all annotations
    if all_annotations:
        framework = ArgumentFramework.from_annotations(all_annotations)
        # Infer relationships
        args = framework.infer_arguments()
        for arg in args:
            framework.arguments[arg.id] = arg
        return framework
    
    return ArgumentFramework(file_path=path)


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI.
    
    Args:
        args: Command line arguments
        
    Returns:
        Exit code (0 for success, non-zero for error)
    """
    parsed_args = parse_args(args)
    
    if parsed_args.command is None:
        print("Error: No command specified. Use 'arguframe analyze'", file=sys.stderr)
        return 1
    
    if parsed_args.command == "analyze":
        # Determine paths to analyze
        path = parsed_args.path
        
        framework = analyze_path(
            path=path,
            recursive=parsed_args.recursive,
            include_types=parsed_args.include,
            exclude_types=parsed_args.exclude,
        )
        
        # Format output
        if parsed_args.format == "json":
            formatter = JSONFormatter()
        elif parsed_args.format == "markdown":
            formatter = MarkdownFormatter()
        else:
            print(f"Error: Unknown format '{parsed_args.format}'", file=sys.stderr)
            return 1
        
        output = formatter.format(framework)
        
        # Write output
        if parsed_args.output:
            output_path = Path(parsed_args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(output, encoding="utf-8")
            print(f"Output written to {parsed_args.output}", file=sys.stderr)
        else:
            print(output)
        
        return 0
    
    return 0


if __name__ == "__main__":
    sys.exit(main())