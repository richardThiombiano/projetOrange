"""Abstract base class for storage implementations."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional


class Storage(ABC):
    """
    Abstract base class for storage operations.

    Provides a unified interface for file storage operations,
    supporting both local filesystem and Dataiku managed folders.
    """

    @abstractmethod
    def write(self, key: str, data: bytes) -> None:
        """
        Write data to storage.

        Parameters:
        key (str): The file path or identifier.
        data (bytes): The data to write.

        Edge Cases:
        - Should create parent directories if they don't exist.
        - Should overwrite existing files.
        """
        pass

    @abstractmethod
    def read(self, key: str) -> bytes:
        """
        Read data from storage.

        Parameters:
        key (str): The file path or identifier.

        Returns:
        bytes: The file content.

        Edge Cases:
        - Should raise FileNotFoundError if file doesn't exist.
        """
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """
        Check if a file exists in storage.

        Parameters:
        key (str): The file path or identifier.

        Returns:
        bool: True if file exists, False otherwise.
        """
        pass

    @abstractmethod
    def list_files(self, prefix: Optional[str] = None) -> List[str]:
        """
        List all files in storage, optionally filtered by prefix.

        Parameters:
        prefix (Optional[str]): Optional prefix to filter files.

        Returns:
        List[str]: List of file paths/identifiers.

        Edge Cases:
        - Returns empty list if no files match.
        """
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        """
        Delete a file from storage.

        Parameters:
        key (str): The file path or identifier.

        Edge Cases:
        - Should not raise error if file doesn't exist.
        """
        pass

    @abstractmethod
    def purge(self, prefix: Optional[str] = None) -> None:
        """
        Delete all files in storage, optionally filtered by prefix.

        Parameters:
        prefix (Optional[str]): Optional prefix to filter files to delete.

        Edge Cases:
        - If prefix is None, deletes all files.
        - Should handle errors gracefully and continue deletion.
        """
        pass

    @abstractmethod
    def get_path(self, key: str) -> Path:
        """
        Get the full path to a file in storage.

        Parameters:
        key (str): The file path or identifier.

        Returns:
        Path: The full path to the file.

        Edge Cases:
        - For Dataiku, may return a temporary path or virtual path.
        """
        pass
