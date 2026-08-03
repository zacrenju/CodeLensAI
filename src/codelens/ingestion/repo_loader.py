from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlparse

from git import Repo


class RepoLoader:
    """Clone and manage GitHub repositories for CodeLensAI."""

    def __init__(self):
        self._temp_dir = None
        self.repo_path = None

    def clone_repo(self, github_url: str) -> Path:
        """Clone a GitHub repository into a temporary directory."""

        self._validate_github_url(github_url)

        self._temp_dir = TemporaryDirectory()

        temp_path = Path(self._temp_dir.name)

        # Extract repository name from URL
        repo_name = self._get_repo_name(github_url)

        # Create a directory using the actual repository name
        target_path = temp_path / repo_name

        try:
            Repo.clone_from(
                url=github_url,
                to_path=target_path,
            )

            self.repo_path = target_path

            return self.repo_path

        except Exception as exc:
            self.cleanup()

            raise RuntimeError(
                f"Failed to clone repository: {github_url}"
            ) from exc

    def cleanup(self) -> None:
        """Delete the temporary cloned repository."""

        if self._temp_dir is not None:
            self._temp_dir.cleanup()
            self._temp_dir = None
            self.repo_path = None

    @staticmethod
    def _get_repo_name(github_url: str) -> str:
        """Extract repository name from GitHub URL."""

        parsed_url = urlparse(github_url)

        repo_name = parsed_url.path.strip("/").split("/")[-1]

        # Remove .git suffix if present
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]

        return repo_name

    @staticmethod
    def _validate_github_url(github_url: str) -> None:
        """Validate that the URL points to a GitHub repository."""

        parsed_url = urlparse(github_url)

        if parsed_url.scheme not in {"http", "https"}:
            raise ValueError(
                "Repository URL must use http or https."
            )

        if parsed_url.netloc != "github.com":
            raise ValueError(
                "Repository URL must point to github.com."
            )

        path_parts = parsed_url.path.strip("/").split("/")

        if len(path_parts) < 2:
            raise ValueError(
                "Invalid GitHub repository URL. "
                "Expected format: "
                "https://github.com/owner/repository"
            )