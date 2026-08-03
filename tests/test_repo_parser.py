from pathlib import Path

from codelens.ingestion.repo_loader import RepoLoader
from codelens.ingestion.repo_parser import RepositoryParser


GITHUB_URL = "https://github.com/octocat/Hello-World"


def test_parse_repository():
    loader = RepoLoader()
    parser = RepositoryParser()

    repo_path: Path | None = None

    try:
        # Step 1: Clone repository
        repo_path = loader.clone_repo(GITHUB_URL)

        # Step 2: Parse repository
        metadata = parser.parse(
            repository_path=repo_path,
            repository_url=GITHUB_URL,
        )

        # Display metadata
        print("\nRepository Metadata")
        print("-------------------")
        print(f"Name: {metadata.name}")
        print(f"URL: {metadata.url}")
        print(f"Local path: {metadata.local_path}")
        print(f"File count: {metadata.file_count}")
        print(f"Directory count: {metadata.directory_count}")
        print(f"Languages: {metadata.languages}")
        print(f"README: {metadata.readme_path}")
        print(
            f"Dependency files: "
            f"{metadata.dependency_files}"
        )
        print(f"Files: {metadata.files}")

        # Assertions
        assert metadata.name == "Hello-World"
        assert metadata.url == GITHUB_URL
        assert metadata.local_path.exists()
        assert metadata.file_count > 0

    finally:
        loader.cleanup()