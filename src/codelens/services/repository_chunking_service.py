"""
Repository Chunking Service

Coordinates the complete repository chunking workflow.

Flow:
Repository
    │
    ▼
RepositoryParser
    │
    ▼
RepositoryMetadata
    │
    ▼
RepoChunker
    │
    ▼
CodeChunk[]
"""

from pathlib import Path
from typing import List

from codelens.chunking.chunk_schema import CodeChunk
from codelens.chunking.repo_chunker import RepoChunker
from codelens.models.repository import RepositoryMetadata


class RepositoryChunkingService:
    """
    Service responsible for chunking an entire repository.
    """

    def __init__(self):
        self.chunker = RepoChunker()

    def chunk_repository(
        self,
        repository_path: Path,
        metadata: RepositoryMetadata,
    ) -> List[CodeChunk]:

        if not repository_path.exists():
            raise FileNotFoundError(repository_path)

        chunks: List[CodeChunk] = []

        repo_metadata = {
            "repository": metadata.name,
            "repository_url": metadata.url,
            "languages": metadata.languages,
            "readme_path": metadata.readme_path,
            "dependency_files": metadata.dependency_files,
        }

        for file in self._iter_repository_files(repository_path):

            try:
                file_chunks = self.chunker.chunk_file(
                    file_path=file,
                    repo_metadata=repo_metadata,
                )

                chunks.extend(file_chunks)

            except Exception as e:
                print(f"Skipping {file}: {e}")

        return chunks

    @staticmethod
    def _iter_repository_files(
        repository_path: Path,
    ):
        """
        Iterate through repository files while skipping
        directories that should never be indexed.
        """

        ignored = {
            ".git",
            ".venv",
            "__pycache__",
            ".pytest_cache",
            ".mypy_cache",
            ".idea",
            ".vscode",
            "node_modules",
            "dist",
            "build",
        }

        for file in repository_path.rglob("*"):

            if not file.is_file():
                continue

            if any(part in ignored for part in file.parts):
                continue

            yield file