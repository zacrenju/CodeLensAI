import ast
from pathlib import Path

from codelens.models.chunks import CodeChunk


class PythonASTChunker:
    """Split Python source code into AST-aware code chunks."""

    def chunk_file(
        self,
        file_path: Path,
        repository: str,
        repository_url: str,
    ) -> list[CodeChunk]:
        """
        Parse a Python file and generate logical code chunks.

        Args:
            file_path: Path to the Python source file.
            repository: Repository name.
            repository_url: GitHub repository URL.

        Returns:
            List of CodeChunk objects.
        """

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        try:
            tree = ast.parse(source)
        except SyntaxError as exc:
            raise ValueError(
                f"Unable to parse Python file: {file_path}"
            ) from exc

        lines = source.splitlines()

        imports = self._extract_imports(tree)

        chunks: list[CodeChunk] = []

        for node in tree.body:

            # Top-level classes
            if isinstance(node, ast.ClassDef):

                class_chunk = self._create_class_chunk(
                    node=node,
                    lines=lines,
                    imports=imports,
                    repository=repository,
                    repository_url=repository_url,
                    file_path=file_path,
                )

                chunks.append(class_chunk)

                # Extract methods inside the class
                for child in node.body:

                    if isinstance(
                        child,
                        (
                            ast.FunctionDef,
                            ast.AsyncFunctionDef,
                        ),
                    ):
                        method_chunk = self._create_method_chunk(
                            node=child,
                            class_name=node.name,
                            lines=lines,
                            imports=imports,
                            repository=repository,
                            repository_url=repository_url,
                            file_path=file_path,
                        )

                        chunks.append(method_chunk)

            # Top-level functions
            elif isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            ):

                function_chunk = self._create_function_chunk(
                    node=node,
                    lines=lines,
                    imports=imports,
                    repository=repository,
                    repository_url=repository_url,
                    file_path=file_path,
                )

                chunks.append(function_chunk)

        return chunks

    def _create_class_chunk(
        self,
        node: ast.ClassDef,
        lines: list[str],
        imports: list[str],
        repository: str,
        repository_url: str,
        file_path: Path,
    ) -> CodeChunk:

        content = self._get_source_segment(
            lines,
            node,
        )

        return CodeChunk(
            content=content,
            repository=repository,
            repository_url=repository_url,
            file_path=str(file_path),
            language="Python",
            chunk_type="class",
            name=node.name,
            class_name=node.name,
            parent=None,
            start_line=node.lineno,
            end_line=node.end_lineno,
            imports=imports,
            docstring=ast.get_docstring(node),
        )

    def _create_method_chunk(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        class_name: str,
        lines: list[str],
        imports: list[str],
        repository: str,
        repository_url: str,
        file_path: Path,
    ) -> CodeChunk:

        content = self._get_source_segment(
            lines,
            node,
        )

        return CodeChunk(
            content=content,
            repository=repository,
            repository_url=repository_url,
            file_path=str(file_path),
            language="Python",
            chunk_type="method",
            name=node.name,
            class_name=class_name,
            parent=class_name,
            start_line=node.lineno,
            end_line=node.end_lineno,
            imports=imports,
            docstring=ast.get_docstring(node),
        )

    def _create_function_chunk(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        lines: list[str],
        imports: list[str],
        repository: str,
        repository_url: str,
        file_path: Path,
    ) -> CodeChunk:

        content = self._get_source_segment(
            lines,
            node,
        )

        return CodeChunk(
            content=content,
            repository=repository,
            repository_url=repository_url,
            file_path=str(file_path),
            language="Python",
            chunk_type="function",
            name=node.name,
            class_name=None,
            parent=None,
            start_line=node.lineno,
            end_line=node.end_lineno,
            imports=imports,
            docstring=ast.get_docstring(node),
        )

    @staticmethod
    def _extract_imports(
        tree: ast.AST,
    ) -> list[str]:
        """Extract import statements from the module."""

        imports: list[str] = []

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for alias in node.names:
                    imports.append(
                        f"import {alias.name}"
                    )

            elif isinstance(node, ast.ImportFrom):

                module = node.module or ""

                imported_names = ", ".join(
                    alias.name
                    for alias in node.names
                )

                imports.append(
                    f"from {module} import "
                    f"{imported_names}"
                )

        return sorted(set(imports))

    @staticmethod
    def _get_source_segment(
        lines: list[str],
        node: ast.AST,
    ) -> str:
        """Extract source code corresponding to an AST node."""

        if (
            node.lineno is None
            or node.end_lineno is None
        ):
            return ""

        start = node.lineno - 1
        end = node.end_lineno

        return "\n".join(
            lines[start:end]
        )