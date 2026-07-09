"""Local filesystem storage implementation."""

from pathlib import Path
from typing import List, Optional

from loguru import logger

from .storage import Storage


class LocalStorage(Storage):
    """
    Local filesystem storage implementation.

    Stores files in a local directory structure.
    """

    def __init__(self, base_path: Path) -> None:
        """
        Initialize local storage with a base directory path.

        Parameters:
        base_path (Path): The base directory for file storage.

        Edge Cases:
        - Creates the base directory if it doesn't exist.
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized LocalStorage at {self.base_path}")

    def _get_full_path(self, key: str) -> Path:
        """
        Get the full path for a given key.

        Parameters:
        key (str): The file identifier/path.

        Returns:
        Path: The full path including base_path.
        """
        return self.base_path / key

    def write(self, key: str, data: bytes) -> None:
        """
        Write data to a local file.

        Parameters:
        key (str): The file path relative to base_path.
        data (bytes): The data to write.

        Edge Cases:
        - Creates parent directories if they don't exist.
        - Overwrites existing files.
        """
        file_path = self._get_full_path(key)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "wb") as f:
            f.write(data)

        # logger.debug(f"Wrote {len(data)} bytes to {file_path}")

    def read(self, key: str) -> bytes:
        """
        Read data from a local file.

        Parameters:
        key (str): The file path relative to base_path.

        Returns:
        bytes: The file content.

        Edge Cases:
        - Raises FileNotFoundError if file doesn't exist.
        """
        file_path = self._get_full_path(key)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(file_path, "rb") as f:
            data = f.read()

        # logger.debug(f"Read {len(data)} bytes from {file_path}")
        return data

    def exists(self, key: str) -> bool:
        """
        Check if a file exists.

        Parameters:
        key (str): The file path relative to base_path.

        Returns:
        bool: True if file exists, False otherwise.
        """
        return self._get_full_path(key).exists()

    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List all files in storage, optionally filtered by prefix.

        Parameters:
        prefix (Optional[str]): Optional prefix to filter files.

        Returns:
        List[str]: List of file paths relative to base_path.

        Edge Cases:
        - Returns empty list if no files match.
        - Recursively lists files in subdirectories.
        """
        search_path = self.base_path if prefix is None else self.base_path / prefix

        if not search_path.exists():
            return []

        files = []
        for file_path in search_path.rglob("*"):
            if file_path.is_file():
                relative_path = file_path.relative_to(self.base_path)
                files.append(str(relative_path))

        # logger.debug(f"Listed {len(files)} files with prefix '{prefix}'")
        return sorted(files)

    def delete(self, key: str) -> None:
        """
        Delete a file from storage.

        Parameters:
        key (str): The file path relative to base_path.

        Edge Cases:
        - Does not raise error if file doesn't exist.
        """
        file_path = self._get_full_path(key)

        if file_path.exists():
            file_path.unlink()
            # logger.debug(f"Deleted {file_path}")
        else:
            logger.debug(f"File not found, nothing to delete: {file_path}")

    def purge(self, prefix: Optional[str] = None) -> None:
        """
        Delete all files in storage, optionally filtered by prefix.

        Parameters:
        prefix (Optional[str]): Optional prefix to filter files to delete.

        Edge Cases:
        - If prefix is None, deletes all files in base_path.
        - Handles errors gracefully and continues deletion.
        """

        # do nothing

        # files_to_delete = self.list_files(prefix)

        # for file_key in files_to_delete:
        #     try:
        #         self.delete(file_key)
        #     except Exception as e:
        #         logger.error(f"Failed to delete {file_key}: {e}")

        # logger.info(f"Purged {len(files_to_delete)} files with prefix '{prefix}'")

    def get_path(self, key: str) -> Path:
        """
        Get the full path to a file.

        Parameters:
        key (str): The file path relative to base_path.

        Returns:
        Path: The full path to the file.
        """
        return self._get_full_path(key)
