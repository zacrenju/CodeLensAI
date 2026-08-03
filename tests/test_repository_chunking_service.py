from codelens.ingestion.repo_loader import RepoLoader
from codelens.ingestion.repo_parser import RepositoryParser
from codelens.services.repository_chunking_service import (
    RepositoryChunkingService,
)


def test_repository_chunking():

    repo_url = "https://github.com/octocat/Hello-World"

    loader = RepoLoader()

    try:
        # Clone repository
        repo_path = loader.clone_repo(repo_url)

        print(f"\nRepository cloned to:\n{repo_path}")

        # Parse repository metadata
        parser = RepositoryParser()

        metadata = parser.parse(
            repository_path=repo_path,
            repository_url=repo_url,
        )

        print("\nRepository Metadata")
        print("--------------------")
        print(f"Name        : {metadata.name}")
        print(f"Files       : {metadata.file_count}")
        print(f"Directories : {metadata.directory_count}")
        print(f"Languages   : {metadata.languages}")

        # Chunk repository
        service = RepositoryChunkingService()

        chunks = service.chunk_repository(
            repository_path=repo_path,
            metadata=metadata,
        )

        print("\nGenerated Chunks")
        print("--------------------")
        print(f"Total chunks : {len(chunks)}")

        for i, chunk in enumerate(chunks[:10], start=1):

            print(f"\nChunk {i}")
            print(f"Type : {chunk.chunk_type}")
            print(f"File : {chunk.file_path}")

            if chunk.ast.name:
                print(f"Name : {chunk.ast.name}")

            print(
                f"Lines: {chunk.span.start_line} - {chunk.span.end_line}"
            )

        assert len(chunks) > 0

    finally:
        loader.cleanup()