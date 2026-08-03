from pathlib import Path
from urllib.parse import urlparse

from codelens.models.repository import RepositoryMetadata


class RepositoryParser:
    """Analyze a cloned repository and collect metadata."""

    # Directories that should not be analyzed.
    IGNORED_DIRECTORIES = {
        ".git",
        ".venv",
        "venv",
        "env",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "node_modules",
        "dist",
        "build",
        ".idea",
        ".vscode",
    }

    # Map file extensions to programming languages.
    LANGUAGE_MAP = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".go": "Go",
        ".rs": "Rust",
        ".c": "C",
        ".h": "C",
        ".cpp": "C++",
        ".cc": "C++",
        ".cxx": "C++",
        ".cs": "C#",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".sql": "SQL",
    }

    # Files considered README files.
    README_FILES = {
        "README",
        "README.md",
        "README.rst",
        "README.txt",
    }

    # Files that usually contain dependency information.
    DEPENDENCY_FILES = {
        "requirements.txt",
        "requirements-dev.txt",
        "pyproject.toml",
        "Pipfile",
        "Pipfile.lock",
        "package.json",
        "package-lock.json",
        "yarn.lock",
        "pom.xml",
        "build.gradle",
        "go.mod",
        "Cargo.toml",
    }

    def parse(
        self,
        repository_path: Path,
        repository_url: str,
    ) -> RepositoryMetadata:
        """
        Parse a cloned repository and collect metadata.

        Args:
            repository_path: Path to the cloned repository.
            repository_url: Original GitHub repository URL.

        Returns:
            RepositoryMetadata containing repository information.

        Raises:
            ValueError: If the repository path does not exist
                or is not a directory.
        """

        if not repository_path.exists():
            raise ValueError(
                f"Repository path does not exist: {repository_path}"
            )

        if not repository_path.is_dir():
            raise ValueError(
                f"Repository path is not a directory: {repository_path}"
            )

        files: list[str] = []
        directories: list[str] = []
        languages: set[str] = set()
        dependency_files: list[str] = []

        readme_path: str | None = None

        for path in self._walk_repository(repository_path):

            relative_path = path.relative_to(repository_path)
            relative_path_str = str(relative_path)

            if path.is_dir():
                directories.append(relative_path_str)
                continue

            # Add file to repository file list
            files.append(relative_path_str)

            # Detect programming language
            language = self._detect_language(path)

            if language:
                languages.add(language)

            # Detect README
            if path.name in self.README_FILES:
                readme_path = relative_path_str

            # Detect dependency files
            if path.name in self.DEPENDENCY_FILES:
                dependency_files.append(relative_path_str)

        return RepositoryMetadata(
            name=repository_path.name,
            url=repository_url,
            local_path=repository_path,
            files=sorted(files),
            directories=sorted(directories),
            languages=sorted(languages),
            file_count=len(files),
            directory_count=len(directories),
            readme_path=readme_path,
            dependency_files=sorted(dependency_files),
        )

    def _walk_repository(self, repository_path: Path):
        """
        Walk the repository while ignoring unnecessary directories.
        """

        for path in repository_path.rglob("*"):

            # Ignore files/directories that are inside
            # excluded directories.
            if any(
                part in self.IGNORED_DIRECTORIES
                for part in path.relative_to(repository_path).parts
            ):
                continue

            yield path

    def _detect_language(self, path: Path) -> str | None:
        """Detect programming language based on file extension."""

        return self.LANGUAGE_MAP.get(
            path.suffix.lower()
        )