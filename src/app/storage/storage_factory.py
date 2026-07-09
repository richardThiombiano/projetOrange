"""Storage factory for creating appropriate storage instances."""

import os
from pathlib import Path
from typing import Optional

from loguru import logger

from src.config import Settings

from .dataiku_storage import DataikuStorage
from .local_storage import LocalStorage
from .storage import Storage


class StorageFactory:
    """
    Factory class for creating storage instances.

    Automatically determines whether to use local or Dataiku storage
    based on environment configuration.
    """

    @staticmethod
    def create_storage(
        folder_id: Optional[str] = None,
        local_path: Optional[Path] = None,
        force_local: bool = False,
    ) -> Storage:
        """
        Create a storage instance based on environment and parameters.

        Parameters:
        folder_id (Optional[str]): Dataiku managed folder ID. Required if in Dataiku environment.
        local_path (Optional[Path]): Local storage path. Required if not in Dataiku or force_local=True.
        force_local (bool): Force local storage even if in Dataiku environment.

        Returns:
        Storage: An instance of LocalStorage or DataikuStorage.

        Edge Cases:
        - Uses Dataiku storage if DATAIKU env var is "True" and not force_local.
        - Falls back to local storage if folder_id is None or force_local is True.
        - Raises ValueError if required parameters are missing.
        """
        is_dataiku = os.getenv("DATAIKU", "") == "True"

        if is_dataiku and not force_local and folder_id:
            logger.info(f"Creating DataikuStorage for folder '{folder_id}'")
            return DataikuStorage(folder_id=folder_id)
        else:
            if local_path is None:
                raise ValueError("local_path is required for LocalStorage")

            logger.info(f"Creating LocalStorage at {local_path}")
            return LocalStorage(base_path=local_path)

    @staticmethod
    def create_from_settings(
        settings: Settings,
        folder_type: str,
        force_local: bool = False,
    ) -> Storage:
        """
        Create a storage instance using Settings configuration.

        Parameters:
        settings (Settings): Application settings instance.
        folder_type (str): Type of folder ('qa', 'proposal', 'business_proposal', 'requirement_matrix', 'kpi').
        force_local (bool): Force local storage even if in Dataiku environment.

        Returns:
        Storage: An instance of LocalStorage or DataikuStorage.

        Edge Cases:
        - Maps folder_type to appropriate Dataiku folder ID and local path from settings.
        - Uses specific local paths configured in settings for each folder type.
        - Raises ValueError if folder_type is not recognized.
        """
        # Mapping of folder types to Dataiku folder IDs and local paths
        folder_mapping = {
            "qa": {
                "dataiku_folder": settings.dataiku_qa_folder,
                "local_path": settings.local_qa_folder,
            },
            "proposal": {
                "dataiku_folder": settings.dataiku_proposal_folder,
                "local_path": settings.local_proposal_folder,
            },
            "business_proposal": {
                "dataiku_folder": settings.dataiku_business_proposal_folder,
                "local_path": settings.local_business_proposal_folder,
            },
            "requirement_matrix": {
                "dataiku_folder": settings.dataiku_requirement_matrix_folder,
                "local_path": settings.local_requirement_matrix_folder,
            },
            "kpi": {
                "dataiku_folder": settings.dataiku_kpi_folder,
                "local_path": settings.local_kpi_folder,
            },
            "input_config": {
                "dataiku_folder": settings.dataiku_input_config_folder,
                "local_path": settings.local_input_config_folder,
            },
        }

        if folder_type not in folder_mapping:
            raise ValueError(f"Unknown folder_type '{folder_type}'. Must be one of: {', '.join(folder_mapping.keys())}")

        config = folder_mapping[folder_type]
        folder_id = config["dataiku_folder"]
        local_path = config["local_path"]

        return StorageFactory.create_storage(
            folder_id=folder_id,
            local_path=local_path,
            force_local=force_local,
        )


def get_storage(
    folder_id: Optional[str] = None,
    local_path: Optional[Path] = None,
    force_local: bool = False,
) -> Storage:
    """
    Convenience function to create a storage instance.

    Parameters:
    folder_id (Optional[str]): Dataiku managed folder ID.
    local_path (Optional[Path]): Local storage path.
    force_local (bool): Force local storage even if in Dataiku environment.

    Returns:
    Storage: An instance of LocalStorage or DataikuStorage.

    Edge Cases:
    - This is a convenience wrapper around StorageFactory.create_storage.
    """
    return StorageFactory.create_storage(
        folder_id=folder_id,
        local_path=local_path,
        force_local=force_local,
    )
