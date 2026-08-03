from codelens.ingestion.repo_loader import RepoLoader
from codelens.ingestion.repo_parser import RepositoryParser
from codelens.services.repository_chunking_service import (
    RepositoryChunkingService,
)


def main():

    loader = RepoLoader()

    try:

        repo_path = loader.clone_repo(
            "https://github.com/octocat/Hello-World"
        )

        parser = RepositoryParser()

        metadata = parser.parse(repo_path)

        service = RepositoryChunkingService()

        chunks = service.chunk_repository(
            repository_path=repo_path,
            metadata=metadata,
        )

        print()

        print("=" * 60)
        print("Repository Summary")
        print("=" * 60)

        print(metadata.name)
        print(metadata.file_count)
        print(metadata.languages)

        print()

        print("=" * 60)
        print("Generated Chunks")
        print("=" * 60)

        print(len(chunks))

        print()

        for chunk in chunks[:10]:

            print("-----------------------------")
            print(chunk.chunk_type)
            print(chunk.file_path)

            if chunk.ast.name:
                print(chunk.ast.name)

            print(chunk.span.start_line, chunk.span.end_line)

    finally:

        loader.cleanup()


if __name__ == "__main__":
    main()