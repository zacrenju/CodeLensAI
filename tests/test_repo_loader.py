from pathlib import Path

from codelens.ingestion.repo_loader import RepoLoader


def test_clone_repo():
    loader = RepoLoader()

    try:
        repo_path = loader.clone_repo(
            "https://github.com/octocat/Hello-World"
        )

        print(f"\nCloned repository path: {repo_path}")

        # Verify the directory exists
        assert repo_path.exists()
        assert repo_path.is_dir()

        # Verify that the cloned repository contains files
        files = list(repo_path.iterdir())

        print("Files/folders found:")
        for file in files:
            print(f"  - {file.name}")

        assert len(files) > 0

    finally:
        loader.cleanup()

    # After cleanup, temporary directory should be removed
    assert not Path(repo_path).exists()