from pathlib import Path

from pydantic import BaseModel, Field


class RepositoryMetadata(BaseModel):
    name: str
    url: str
    local_path: Path

    branch: str | None = None
    default_branch: str | None = None

    description: str | None = None

    readme_path: str | None = None

    dependency_files: list[str] = Field(default_factory=list)

    languages: list[str] = Field(default_factory=list)

    files: list[str] = Field(default_factory=list)

    directories: list[str] = Field(default_factory=list)

    file_count: int = 0
    directory_count: int = 0

    entry_points: list[str] = Field(default_factory=list)

    config_files: list[str] = Field(default_factory=list)

    test_directories: list[str] = Field(default_factory=list)